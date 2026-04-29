"""
AutoPress SQLAlchemy 모델 정의 (18개 테이블)
"""
from sqlalchemy import (
    Column, Integer, String, Float, Text, Date, ForeignKey
)
from sqlalchemy.orm import relationship
from database import Base


# 1. 거래처
class 거래처(Base):
    __tablename__ = "거래처"
    id = Column(Integer, primary_key=True, autoincrement=True)
    상호 = Column(String, nullable=False)
    대표자 = Column(String)
    사업자번호 = Column(String)
    대표번호 = Column(String)
    담당자명 = Column(String)
    담당자연락처 = Column(String)
    담당자이메일 = Column(String)
    할인율 = Column(Float, default=0.0)
    거래상태 = Column(String, default="활성")  # 활성/휴면/종료
    비고 = Column(Text)

    주소목록 = relationship("거래처_주소", back_populates="거래처", cascade="all, delete-orphan")
    견적목록 = relationship("견적", back_populates="거래처")
    작업목록 = relationship("작업", back_populates="거래처")
    정산목록 = relationship("정산", back_populates="거래처")


# 2. 거래처_주소
class 거래처_주소(Base):
    __tablename__ = "거래처_주소"
    id = Column(Integer, primary_key=True, autoincrement=True)
    거래처id = Column(Integer, ForeignKey("거래처.id"), nullable=False)
    구분 = Column(String)  # 본사/지사
    주소 = Column(String)
    비고 = Column(Text)

    거래처 = relationship("거래처", back_populates="주소목록")


# 3. 견적
class 견적(Base):
    __tablename__ = "견적"
    id = Column(Integer, primary_key=True, autoincrement=True)
    거래처id = Column(Integer, ForeignKey("거래처.id"), nullable=False)
    인쇄물종류id = Column(Integer, ForeignKey("인쇄물종류.id"))
    인쇄물명 = Column(String)
    수량 = Column(Integer)
    견적금액 = Column(Float)
    견적일 = Column(Date)
    유효기간 = Column(Date)
    담당자 = Column(String)
    수주여부 = Column(String, default="미확정")  # 수주확정/미확정/취소
    파일경로 = Column(String)
    비고 = Column(Text)

    거래처 = relationship("거래처", back_populates="견적목록")
    인쇄물종류 = relationship("인쇄물종류")


# 4. 인쇄물종류
class 인쇄물종류(Base):
    __tablename__ = "인쇄물종류"
    id = Column(Integer, primary_key=True, autoincrement=True)
    대분류 = Column(String, nullable=False)  # 책자류/낱장류/패키지류
    세부종류 = Column(String, nullable=False)

    항목템플릿목록 = relationship(
        "인쇄물_항목템플릿", back_populates="인쇄물종류", cascade="all, delete-orphan"
    )


# 5. 인쇄물_항목템플릿
class 인쇄물_항목템플릿(Base):
    __tablename__ = "인쇄물_항목템플릿"
    id = Column(Integer, primary_key=True, autoincrement=True)
    인쇄물종류id = Column(Integer, ForeignKey("인쇄물종류.id"), nullable=False)
    항목명 = Column(String, nullable=False)
    항목유형 = Column(String)  # 텍스트/숫자/선택
    기본값 = Column(String)
    정렬순서 = Column(Integer, default=0)
    필수여부 = Column(String, default="선택")  # 필수/선택

    인쇄물종류 = relationship("인쇄물종류", back_populates="항목템플릿목록")


# 6. 작업
class 작업(Base):
    __tablename__ = "작업"
    id = Column(Integer, primary_key=True, autoincrement=True)
    견적id = Column(Integer, ForeignKey("견적.id"), nullable=True)
    거래처id = Column(Integer, ForeignKey("거래처.id"), nullable=False)
    인쇄물종류id = Column(Integer, ForeignKey("인쇄물종류.id"))
    기계id = Column(Integer, ForeignKey("기계.id"))
    인쇄물명 = Column(String)
    수량 = Column(Integer)
    작업금액 = Column(Float)
    담당자 = Column(String)
    접수일 = Column(Date)
    납기일 = Column(Date)
    작업상태 = Column(String, default="접수")  # 접수/출력/인쇄/후가공/납품완료
    비고 = Column(Text)

    거래처 = relationship("거래처", back_populates="작업목록")
    견적 = relationship("견적")
    인쇄물종류 = relationship("인쇄물종류")
    기계 = relationship("기계")
    상세목록 = relationship("작업_상세", back_populates="작업", cascade="all, delete-orphan")
    용지목록 = relationship("작업_용지", back_populates="작업", cascade="all, delete-orphan")
    후가공목록 = relationship("작업_후가공", back_populates="작업", cascade="all, delete-orphan")
    납품목록 = relationship("납품", back_populates="작업", cascade="all, delete-orphan")


# 7. 작업_상세
class 작업_상세(Base):
    __tablename__ = "작업_상세"
    id = Column(Integer, primary_key=True, autoincrement=True)
    작업id = Column(Integer, ForeignKey("작업.id"), nullable=False)
    항목명 = Column(String, nullable=False)
    항목값 = Column(String)
    정렬순서 = Column(Integer, default=0)

    작업 = relationship("작업", back_populates="상세목록")


# 8. 기계
class 기계(Base):
    __tablename__ = "기계"
    id = Column(Integer, primary_key=True, autoincrement=True)
    기계명 = Column(String, nullable=False)
    종류 = Column(String)  # 오프셋/디지털
    규격 = Column(String)
    색도 = Column(String)
    상태 = Column(String, default="가동중")  # 가동중/점검중/고장/폐기


# 9. 용지
class 용지(Base):
    __tablename__ = "용지"
    id = Column(Integer, primary_key=True, autoincrement=True)
    대분류 = Column(String)
    용지명 = Column(String, nullable=False)
    평량 = Column(Integer)
    규격 = Column(String)
    재고수량 = Column(Integer, default=0)
    단위 = Column(String, default="매")
    관리부서 = Column(String)
    비고 = Column(Text)

    입출고목록 = relationship("용지_입출고", back_populates="용지", cascade="all, delete-orphan")


# 10. 용지_입출고
class 용지_입출고(Base):
    __tablename__ = "용지_입출고"
    id = Column(Integer, primary_key=True, autoincrement=True)
    용지id = Column(Integer, ForeignKey("용지.id"), nullable=False)
    구분 = Column(String, nullable=False)  # 입고/출고
    수량 = Column(Integer, nullable=False)
    일자 = Column(Date)
    담당자 = Column(String)
    비고 = Column(Text)

    용지 = relationship("용지", back_populates="입출고목록")


# 11. 작업_용지
class 작업_용지(Base):
    __tablename__ = "작업_용지"
    id = Column(Integer, primary_key=True, autoincrement=True)
    작업id = Column(Integer, ForeignKey("작업.id"), nullable=False)
    용지id = Column(Integer, ForeignKey("용지.id"), nullable=False)
    사용수량 = Column(Integer)
    용도 = Column(String)  # 표지/내지/날개표지/띠지/간지/오리꼬미/본지 등 자유입력
    비고 = Column(Text)

    작업 = relationship("작업", back_populates="용지목록")
    용지 = relationship("용지")


# 12. 외주업체
class 외주업체(Base):
    __tablename__ = "외주업체"
    id = Column(Integer, primary_key=True, autoincrement=True)
    업체명 = Column(String, nullable=False)
    대표자 = Column(String)
    연락처 = Column(String)
    담당자명 = Column(String)
    담당자연락처 = Column(String)
    주소 = Column(String)
    전문분야 = Column(String)
    거래상태 = Column(String, default="활성")
    비고 = Column(Text)


# 13. 후가공종류
class 후가공종류(Base):
    __tablename__ = "후가공종류"
    id = Column(Integer, primary_key=True, autoincrement=True)
    대분류 = Column(String, nullable=False)  # 코팅/박/접지및제본/기타
    세부종류 = Column(String, nullable=False)
    외주여부 = Column(String, default="자체")  # 자체/외주
    외주업체id = Column(Integer, ForeignKey("외주업체.id"), nullable=True)
    외주단가 = Column(Float)
    비고 = Column(Text)

    외주업체 = relationship("외주업체")


# 14. 작업_후가공
class 작업_후가공(Base):
    __tablename__ = "작업_후가공"
    id = Column(Integer, primary_key=True, autoincrement=True)
    작업id = Column(Integer, ForeignKey("작업.id"), nullable=False)
    후가공id = Column(Integer, ForeignKey("후가공종류.id"), nullable=False)
    수량 = Column(Integer)
    순서 = Column(Integer, default=0)
    비고 = Column(Text)

    작업 = relationship("작업", back_populates="후가공목록")
    후가공 = relationship("후가공종류")


# 15. 납품
class 납품(Base):
    __tablename__ = "납품"
    id = Column(Integer, primary_key=True, autoincrement=True)
    작업id = Column(Integer, ForeignKey("작업.id"), nullable=False)
    납품방식 = Column(String)  # 직접배달/픽업/택배
    납품수량 = Column(Integer)
    납품일 = Column(Date)
    수령인 = Column(String)
    배송지 = Column(String)
    운송장번호 = Column(String)
    비고 = Column(Text)

    작업 = relationship("작업", back_populates="납품목록")


# 16. 정산
class 정산(Base):
    __tablename__ = "정산"
    id = Column(Integer, primary_key=True, autoincrement=True)
    거래처id = Column(Integer, ForeignKey("거래처.id"), nullable=False)
    정산월 = Column(String)  # 예: 2026-04
    청구금액 = Column(Float)
    세금계산서여부 = Column(String, default="미발행")
    세금계산서발행일 = Column(Date)
    비고 = Column(Text)

    거래처 = relationship("거래처", back_populates="정산목록")
    수금이력목록 = relationship("수금이력", back_populates="정산", cascade="all, delete-orphan")
    미수금목록 = relationship("미수금", back_populates="정산", cascade="all, delete-orphan")


# 17. 수금이력
class 수금이력(Base):
    __tablename__ = "수금이력"
    id = Column(Integer, primary_key=True, autoincrement=True)
    정산id = Column(Integer, ForeignKey("정산.id"), nullable=False)
    수금액 = Column(Float)
    수금일 = Column(Date)
    수금방법 = Column(String)  # 계좌이체/현금/수표/기타
    비고 = Column(Text)

    정산 = relationship("정산", back_populates="수금이력목록")


# 18. 미수금
class 미수금(Base):
    __tablename__ = "미수금"
    id = Column(Integer, primary_key=True, autoincrement=True)
    정산id = Column(Integer, ForeignKey("정산.id"), nullable=False)
    미수금액 = Column(Float)
    연체월수 = Column(Integer, default=0)
    해결여부 = Column(String, default="미해결")  # 미해결/수금완료/부도/대손처리/기타
    해결일 = Column(Date)
    비고 = Column(Text)

    정산 = relationship("정산", back_populates="미수금목록")
