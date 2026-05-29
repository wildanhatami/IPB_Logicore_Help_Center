from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.sql import func

from app.core.database import Base


class Notifikasi(Base):
    __tablename__ = "notifikasi"

    id_notifikasi = Column(Integer, primary_key=True, index=True)
    id_user = Column(Integer, ForeignKey("users.id_user"), nullable=False, index=True)
    id_ticket = Column(Integer, ForeignKey("tickets.id"), nullable=True, index=True)
    jenis = Column(String, nullable=False, default="EMAIL")
    judul = Column(String, nullable=False)
    pesan = Column(Text, nullable=False)
    email_tujuan = Column(String, nullable=False)
    status_baca = Column(Boolean, nullable=False, default=False)
    status_kirim = Column(String, nullable=False, default="PENDING")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    sent_at = Column(DateTime(timezone=True), nullable=True)
