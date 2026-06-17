from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=8, max_length=128)
    role: str = Field(default="instructor", pattern="^(instructor|student)$")


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"


class UserOut(BaseModel):
    id: int
    email: str
    name: str
    role: str

    class Config:
        from_attributes = True


class AssignmentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = ""
    due_date: Optional[datetime] = None


class AssignmentOut(BaseModel):
    id: int
    title: str
    description: str
    access_code: str
    due_date: Optional[datetime]
    created_at: datetime
    submission_count: int = 0

    class Config:
        from_attributes = True


class SubmissionCreate(BaseModel):
    student_name: str = Field(min_length=2, max_length=120)
    student_email: str = ""
    text: str = Field(min_length=20)


class SubmissionOut(BaseModel):
    id: int
    assignment_id: int
    student_name: str
    student_email: str
    ai_score: float
    plagiarism_score: float = 0.0
    analysis_json: str
    plagiarism_json: str = "{}"
    status: str
    created_at: datetime
    content_preview: str = ""

    class Config:
        from_attributes = True


class PlagiarismCheckRequest(BaseModel):
    text: str = Field(min_length=20)
    assignment_id: Optional[int] = None


class PlagiarismMatch(BaseModel):
    submission_id: int
    student_name: str
    similarity: float


class PlagiarismCheckResponse(BaseModel):
    plagiarism_score: float
    matches: list[PlagiarismMatch]
    flagged: bool
    match_count: int = 0


class HumanizeRequest(BaseModel):
    text: str
    p_syn: float = Field(default=0.2, ge=0.0, le=1.0)
    p_trans: float = Field(default=0.2, ge=0.0, le=1.0)
    preserve_linebreaks: bool = True


class HumanizeResponse(BaseModel):
    humanized_text: str
    orig_word_count: int
    orig_sentence_count: int
    new_word_count: int
    new_sentence_count: int
    words_added: int
    sentences_added: int


class DetectRequest(BaseModel):
    text: str = Field(min_length=20)


class DetectResponse(BaseModel):
    ai_score: float
    percentages: dict
    sentence_count: int


class PdfDetectResponse(BaseModel):
    ai_score: float
    percentages: dict
    sentence_count: int
    word_count: int
    extracted_preview: str
