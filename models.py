from datetime import UTC, datetime #UTC for timestams

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

# Mapped[int] dice il tipo Python dell'attributo, mentre mapped_column(Integer, ...) dice come è fatta la colonna SQL. 
# Mapped[str | None] dice anche che la colonna può essere NULL.
class User(Base):
    __tablename__ = "users" #better to introduce users now and develop knowing its there than later after we introduce authentication

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True) #primary_key=True -> increment
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False) # unique=True -> no duplicate
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    image_file: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
        default=None,
    )

    # in the following we have [Post] but is defined in the following class Post(Base), since Python versions > 3.1.4 it is not a problem
    posts: Mapped[list[Post]] = relationship(back_populates="author") #this maps the different post from the same author
                                                                      # this will allows us to do something like user.posts -> to get all the post from that user

    @property
    def image_path(self) -> str:
        if self.image_file:
            return f"/media/profile_pics/{self.image_file}"
        return "/static/profile_pics/default.jpg"


class Post(Base):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), #Foreing Key used here on the key users.id ensures that a post is linked to an exhisting author -> index=True
        nullable=False,
        index=True,
    )
    date_posted: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), #-> python stores dates as str but when we will migrate to Postgress we will have dates stores as dates
        default=lambda: datetime.now(UTC),
    )

    author: Mapped[User] = relationship(back_populates="posts") # like before we use this to do post.user and retrive the user