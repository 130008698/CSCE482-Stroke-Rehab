from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.base import Base

class VRFrame(Base):
  __tablename__ = 'vr_frames'

  id: Mapped[int] = mapped_column(primary_key=True)
  vr_session_id: Mapped[int] = mapped_column(ForeignKey('vr_sessions.id'))
  timestamp: Mapped[float]

  # Right controller
  right_x: Mapped[float]
  right_y: Mapped[float]
  right_z: Mapped[float]
  right_roll: Mapped[float]
  right_pitch: Mapped[float]
  right_yaw: Mapped[float]

  # Left controller
  left_x: Mapped[float]
  left_y: Mapped[float]
  left_z: Mapped[float]
  left_roll: Mapped[float]
  left_pitch: Mapped[float]
  left_yaw: Mapped[float]

  vr_session: Mapped['VRSession'] = relationship(back_populates='frames')

  def dict(self):
    return {c.name: getattr(self, c.name) for c in self.__table__.columns}
