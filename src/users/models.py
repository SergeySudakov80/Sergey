from typing import List

from sqlalchemy import Integer, String, ForeignKey, Table, Column
from sqlalchemy.orm import relationship, Mapped, mapped_column, backref

from src.database import Base


followers = Table(
    'followers',
    Base.metadata,
    Column('follower_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('followed_id', Integer, ForeignKey('users.id'), primary_key=True)
)


class User(Base):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    api_key: Mapped[str] = mapped_column(String(50), nullable=False)
    following: Mapped[List['User']] = relationship('User',
                                                     secondary=followers,
                                                     primaryjoin=followers.c.follower_id == id,
                                                     secondaryjoin=followers.c.followed_id == id,
                                                     back_populates='followers',
                                                        lazy='select')

    followers: Mapped[List['User']] = relationship('User',
                                                        secondary=followers,
                                                        primaryjoin=followers.c.followed_id == id,
                                                        secondaryjoin=followers.c.follower_id == id,
                                                        back_populates='following',
                                                  lazy='select')
