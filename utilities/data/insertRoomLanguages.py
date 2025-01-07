from sqlalchemy import create_engine, Table, MetaData
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine('sqlite:///test.db')
metadata = MetaData()
metadata.reflect(bind=engine)

Base = declarative_base()

class Room(Base):
    __table__ = metadata.tables['RoomLanguages']

Session = sessionmaker(bind=engine)
session = Session()

room_languages_data = [
    {"roomId": 0, "languageId": 1},
    {"roomId": 0, "languageId": 3},
    {"roomId": 1, "languageId": 2},
    {"roomId": 1, "languageId": 4},
    {"roomId": 2, "languageId": 1},
    {"roomId": 2, "languageId": 5},
    {"roomId": 3, "languageId": 2},
    {"roomId": 3, "languageId": 3},
    {"roomId": 4, "languageId": 1},
    {"roomId": 5, "languageId": 4},
    {"roomId": 5, "languageId": 5},
    {"roomId": 6, "languageId": 1},
    {"roomId": 6, "languageId": 2},
    {"roomId": 7, "languageId": 3},
    {"roomId": 8, "languageId": 2},
    {"roomId": 8, "languageId": 4},
    {"roomId": 9, "languageId": 1},
    {"roomId": 9, "languageId": 5},
    {"roomId": 10, "languageId": 3},
    {"roomId": 11, "languageId": 4},
    {"roomId": 11, "languageId": 5},
    {"roomId": 12, "languageId": 1},
    {"roomId": 13, "languageId": 2},
    {"roomId": 14, "languageId": 3},
    {"roomId": 15, "languageId": 1},
    {"roomId": 16, "languageId": 4},
    {"roomId": 17, "languageId": 5},
    {"roomId": 18, "languageId": 2},
    {"roomId": 19, "languageId": 3},
    {"roomId": 20, "languageId": 1}
]

session.bulk_insert_mappings(Room, room_languages_data)
session.commit()