from typing import List
from sqlalchemy import Integer, String, ForeignKey, Table, Column
from sqlalchemy.orm import relationship, Mapped, mapped_column

from src.database import Base

followers = Table(
    'followers',
    Base.metadata,
    Column('follower_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('followed_id', Integer, ForeignKey('users.id'), primary_key=True)
)


class User(Base):
    __tablename__ = "users"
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

    tweets: Mapped[List['Tweet']] = relationship('Tweet', backref='user', cascade='all, delete')
    likes: Mapped[List['Like']] = relationship('Like', backref='user', cascade='all, delete')

    def to_json(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Like(Base):
    __tablename__ = "likes"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id', ondelete='CASCADE'))
    tweets_id: Mapped[int] = mapped_column(Integer, ForeignKey('tweets.id', ondelete='CASCADE'))


class Tweet(Base):
    __tablename__ = "tweets"
    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str] = mapped_column(String(200), nullable=False)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'))
    likes: Mapped[List['Like']] = relationship('Like', backref='tweet', cascade='all, delete')
    images: Mapped[List['Image']] = relationship(backref='tweet', cascade='all, delete')

    def to_json(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Image(Base):
    __tablename__ = "images"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    tweets_id: Mapped[int] = mapped_column(ForeignKey('tweets.id', ondelete='CASCADE'), nullable=True)
    media_path: Mapped[str]
