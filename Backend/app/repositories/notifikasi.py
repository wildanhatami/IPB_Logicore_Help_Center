from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.notifikasi import Notifikasi


class NotifikasiRepository:
    @staticmethod
    def create_notification(
        db: Session,
        *,
        user_id: int,
        ticket_id: int | None,
        jenis: str,
        judul: str,
        pesan: str,
        email_tujuan: str,
    ) -> Notifikasi:
        notification = Notifikasi(
            id_user=user_id,
            id_ticket=ticket_id,
            jenis=jenis,
            judul=judul,
            pesan=pesan,
            email_tujuan=email_tujuan,
            status_kirim="PENDING",
        )
        db.add(notification)
        db.commit()
        db.refresh(notification)
        return notification

    @staticmethod
    def update_delivery_status(
        db: Session,
        *,
        notification_id: int,
        status_kirim: str,
    ) -> None:
        notification = (
            db.query(Notifikasi)
            .filter(Notifikasi.id_notifikasi == notification_id)
            .first()
        )
        if not notification:
            return

        notification.status_kirim = status_kirim
        if status_kirim == "SENT":
            notification.sent_at = datetime.now(timezone.utc)
        db.commit()
