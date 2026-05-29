import logging
import socket
import smtplib
from email.message import EmailMessage

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.ticket import Ticket
from app.models.user import User
from app.repositories.notifikasi import NotifikasiRepository


logger = logging.getLogger(__name__)


class NotificationService:
    STATUS_LABELS = {
        "PENDING": "Menunggu",
        "RESOLVED": "Selesai",
        "REJECTED": "Ditolak",
    }

    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _ticket_url(ticket_id: int) -> str:
        base_url = (settings.FRONTEND_URL or "").rstrip("/")
        return f"{base_url}/tiket/{ticket_id}" if base_url else f"/tiket/{ticket_id}"

    @staticmethod
    def _is_email_configured() -> bool:
        return all(
            [
                settings.SMTP_HOST,
                settings.SMTP_PORT,
                settings.SMTP_USER,
                settings.SMTP_PASSWORD,
                settings.MAIL_FROM,
            ]
        )

    @staticmethod
    def _safe_email(value: str | None) -> str:
        if not value:
            return "-"
        local, _, domain = value.partition("@")
        if not domain:
            return "***"
        visible = local[:2] if len(local) > 2 else local[:1]
        return f"{visible}***@{domain}"

    @staticmethod
    def _send_email(recipient: str, subject: str, body: str) -> str:
        if not settings.NOTIFICATION_EMAIL_ENABLED:
            logger.warning("Email notification disabled by NOTIFICATION_EMAIL_ENABLED=false")
            return "DISABLED"

        if not NotificationService._is_email_configured():
            logger.error(
                "Email notification configuration incomplete. host=%s port=%s user=%s mail_from=%s tls=%s ssl=%s",
                settings.SMTP_HOST,
                settings.SMTP_PORT,
                NotificationService._safe_email(settings.SMTP_USER),
                NotificationService._safe_email(settings.MAIL_FROM),
                settings.SMTP_USE_TLS,
                settings.SMTP_USE_SSL,
            )
            return "FAILED"

        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = settings.MAIL_FROM
        message["To"] = recipient
        message.set_content(body)

        try:
            logger.info(
                "Sending email via SMTP. host=%s port=%s user=%s mail_from=%s recipient=%s tls=%s ssl=%s",
                settings.SMTP_HOST,
                settings.SMTP_PORT,
                NotificationService._safe_email(settings.SMTP_USER),
                NotificationService._safe_email(settings.MAIL_FROM),
                NotificationService._safe_email(recipient),
                settings.SMTP_USE_TLS,
                settings.SMTP_USE_SSL,
            )
            if settings.SMTP_USE_SSL:
                with smtplib.SMTP_SSL(
                    settings.SMTP_HOST,
                    settings.SMTP_PORT,
                    timeout=20,
                ) as server:
                    server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                    server.send_message(message)
            else:
                with smtplib.SMTP(
                    settings.SMTP_HOST,
                    settings.SMTP_PORT,
                    timeout=20,
                ) as server:
                    server.ehlo()
                    if settings.SMTP_USE_TLS:
                        server.starttls()
                        server.ehlo()
                    server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                    server.send_message(message)
            return "SENT"
        except smtplib.SMTPAuthenticationError as exc:
            logger.exception(
                "SMTP authentication failed. code=%s error=%s user=%s mail_from=%s recipient=%s",
                getattr(exc, "smtp_code", None),
                getattr(exc, "smtp_error", b"").decode(errors="ignore")
                if getattr(exc, "smtp_error", None)
                else str(exc),
                NotificationService._safe_email(settings.SMTP_USER),
                NotificationService._safe_email(settings.MAIL_FROM),
                NotificationService._safe_email(recipient),
            )
            return "FAILED"
        except smtplib.SMTPConnectError as exc:
            logger.exception(
                "SMTP connect failed. code=%s error=%s host=%s port=%s",
                getattr(exc, "smtp_code", None),
                getattr(exc, "smtp_error", b"").decode(errors="ignore")
                if getattr(exc, "smtp_error", None)
                else str(exc),
                settings.SMTP_HOST,
                settings.SMTP_PORT,
            )
            return "FAILED"
        except (smtplib.SMTPServerDisconnected, smtplib.SMTPException) as exc:
            logger.exception(
                "SMTP send failed. type=%s host=%s port=%s recipient=%s message=%s",
                type(exc).__name__,
                settings.SMTP_HOST,
                settings.SMTP_PORT,
                NotificationService._safe_email(recipient),
                str(exc),
            )
            return "FAILED"
        except (TimeoutError, socket.timeout) as exc:
            logger.exception(
                "SMTP timeout. host=%s port=%s recipient=%s message=%s",
                settings.SMTP_HOST,
                settings.SMTP_PORT,
                NotificationService._safe_email(recipient),
                str(exc),
            )
            return "FAILED"
        except OSError as exc:
            logger.exception(
                "SMTP network error. host=%s port=%s recipient=%s errno=%s message=%s",
                settings.SMTP_HOST,
                settings.SMTP_PORT,
                NotificationService._safe_email(recipient),
                getattr(exc, "errno", None),
                str(exc),
            )
            return "FAILED"
        except Exception:
            logger.exception(
                "Unexpected SMTP error. host=%s port=%s recipient=%s",
                settings.SMTP_HOST,
                settings.SMTP_PORT,
                NotificationService._safe_email(recipient),
            )
            return "FAILED"

    def _create_and_send(
        self,
        *,
        user_id: int,
        ticket_id: int,
        jenis: str,
        judul: str,
        pesan: str,
        email_tujuan: str,
    ) -> None:
        notification = NotifikasiRepository.create_notification(
            self.db,
            user_id=user_id,
            ticket_id=ticket_id,
            jenis=jenis,
            judul=judul,
            pesan=pesan,
            email_tujuan=email_tujuan,
        )
        try:
            delivery_status = self._send_email(email_tujuan, judul, pesan)
            NotifikasiRepository.update_delivery_status(
                self.db,
                notification_id=notification.id_notifikasi,
                status_kirim=delivery_status,
            )
        except Exception:
            logger.exception(
                "Unexpected notification delivery error for notification %s",
                notification.id_notifikasi,
            )
            NotifikasiRepository.update_delivery_status(
                self.db,
                notification_id=notification.id_notifikasi,
                status_kirim="FAILED",
            )

    def notify_lecturer_new_ticket(
        self,
        *,
        ticket: Ticket,
        mahasiswa: User,
        dosen: User,
    ) -> None:
        subject = f"Tiket baru dari {mahasiswa.nama}"
        body = (
            f"Halo {dosen.nama},\n\n"
            f"Mahasiswa {mahasiswa.nama} baru saja mengajukan tiket.\n\n"
            f"Subjek: {ticket.subjek}\n"
            f"Status: Menunggu\n"
            f"Silakan cek detail tiket di: {self._ticket_url(ticket.id)}\n\n"
            "Pesan ini dikirim otomatis oleh IPB Logicore Help Center."
        )
        self._create_and_send(
            user_id=dosen.id_user,
            ticket_id=ticket.id,
            jenis="TICKET_CREATED",
            judul=subject,
            pesan=body,
            email_tujuan=dosen.email,
        )

    def notify_student_ticket_updated(
        self,
        *,
        ticket: Ticket,
        mahasiswa: User,
        dosen: User,
    ) -> None:
        status_label = self.STATUS_LABELS.get(ticket.status, ticket.status)
        subject = f"Tanggapan dosen untuk tiket #{ticket.id}"
        comment_block = (
            f"\nKomentar dosen:\n{ticket.komentar_dosen}\n"
            if ticket.komentar_dosen
            else ""
        )
        body = (
            f"Halo {mahasiswa.nama},\n\n"
            f"Dosen {dosen.nama} telah memperbarui tiket Anda.\n\n"
            f"Subjek: {ticket.subjek}\n"
            f"Status terbaru: {status_label}\n"
            f"{comment_block}"
            f"\nLihat detail tiket di: {self._ticket_url(ticket.id)}\n\n"
            "Pesan ini dikirim otomatis oleh IPB Logicore Help Center."
        )
        self._create_and_send(
            user_id=mahasiswa.id_user,
            ticket_id=ticket.id,
            jenis="TICKET_UPDATED",
            judul=subject,
            pesan=body,
            email_tujuan=mahasiswa.email,
        )

    @staticmethod
    def send_ticket_created_notification_task(
        ticket_id: int, mahasiswa_id: int, dosen_id: int | None
    ) -> None:
        if not dosen_id:
            return

        db = SessionLocal()
        try:
            try:
                ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
                mahasiswa = db.query(User).filter(User.id_user == mahasiswa_id).first()
                dosen = db.query(User).filter(User.id_user == dosen_id).first()
                if not ticket or not mahasiswa or not dosen or not dosen.email:
                    return
                NotificationService(db).notify_lecturer_new_ticket(
                    ticket=ticket,
                    mahasiswa=mahasiswa,
                    dosen=dosen,
                )
            except Exception:
                logger.exception("Failed to send lecturer notification for ticket %s", ticket_id)
        finally:
            db.close()

    @staticmethod
    def send_ticket_updated_notification_task(
        ticket_id: int, mahasiswa_id: int | None, dosen_id: int
    ) -> None:
        if not mahasiswa_id:
            return

        db = SessionLocal()
        try:
            try:
                ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
                mahasiswa = db.query(User).filter(User.id_user == mahasiswa_id).first()
                dosen = db.query(User).filter(User.id_user == dosen_id).first()
                if not ticket or not mahasiswa or not dosen or not mahasiswa.email:
                    return
                NotificationService(db).notify_student_ticket_updated(
                    ticket=ticket,
                    mahasiswa=mahasiswa,
                    dosen=dosen,
                )
            except Exception:
                logger.exception("Failed to send student notification for ticket %s", ticket_id)
        finally:
            db.close()
