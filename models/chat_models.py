import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.session import Base

class ChatSession(Base):
    __tablename__ = "chat_sessions"
    __table_args__ = {"schema": "conectadbdevschema"}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String, nullable=True)
    query_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    __table_args__ = {"schema": "conectadbdevschema"}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("conectadbdevschema.chat_sessions.id", ondelete="CASCADE"), nullable=False)
    role = Column(String, nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    session = relationship("ChatSession", back_populates="messages")
 



# import uuid
# from sqlalchemy import Column, String, DateTime, ForeignKey, Text
# from sqlalchemy.dialects.postgresql import UUID
# from sqlalchemy.sql import func
# from sqlalchemy.orm import relationship
# from db.session import Base

# class ChatSession(Base):
#     __tablename__ = "chat_sessions"


#     id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
#     title = Column(String, nullable=True)
#     created_at = Column(DateTime(timezone=True), server_default=func.now())
#     updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
#     messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")

# class ChatMessage(Base):
#     __tablename__ = "chat_messages"

#     id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
#     session_id = Column(UUID(as_uuid=True), ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False)
#     role = Column(String, nullable=False)  # 'user' or 'assistant'
#     content = Column(Text, nullable=False)
#     created_at = Column(DateTime(timezone=True), server_default=func.now())

#     session = relationship("ChatSession", back_populates="messages")
