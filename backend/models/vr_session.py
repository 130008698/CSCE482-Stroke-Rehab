from sqlalchemy import Column, ForeignKey, Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from typing import List
from models.base import Base

class VRSession(Base):
  __tablename__ = 'vr_sessions'

  id: Mapped[int] = mapped_column(primary_key=True)
  name: Mapped[str]
  source: Mapped[str]  # 'upload' or 'api_sync'
  duration_seconds: Mapped[float]
  frame_count: Mapped[int]
  createdAt = Column(DateTime(timezone=True), server_default=func.now())

  patient_id = Column(Integer, ForeignKey('users.id'))
  patient = relationship("User", back_populates="vr_sessions")
  frames: Mapped[List['VRFrame']] = relationship(cascade='all, delete', back_populates='vr_session', order_by='VRFrame.timestamp')

  def __repr__(self) -> str:
    return f'VRSession({self.dict()})'

  def dict(self):
    session_dict = {c.name: getattr(self, c.name) for c in self.__table__.columns}
    if self.patient:
      session_dict['patient_id'] = self.patient.id
    else:
      session_dict['patient_id'] = None
    return session_dict
