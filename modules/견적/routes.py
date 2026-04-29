"""
견적 모듈 라우트
"""
from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash

from database import get_session
from models import 견적, 거래처, 인쇄물종류, 작업

견적_bp = Blueprint(
    "견적",
    __name__,
    url_prefix="/견적",
    template_folder="../../templates",
)


def _parse_date(s):
    if not s:
        return None
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        return None


def _parse_float(s):
    try:
        return float(s) if s not in (None, "") else None
    except ValueError:
        return None


def _parse_int(s):
    try:
        return int(s) if s not in (None, "") else None
    except ValueError:
        return None


# ---------- 목록 ----------
@견적_bp.route("/")
def list_견적():
    db = get_session()
    상태 = request.args.get("수주여부", "전체")
    q = db.query(견적).order_by(견적.id.desc())
    if 상태 != "전체":
        q = q.filter(견적.수주여부 == 상태)
    견적목록 = q.all()
    # 거래처명 매핑
    거래처맵 = {c.id: c.상호 for c in db.query(거래처).all()}
    db.close()
    return render_template(
        "견적/list.html",
        견적목록=견적목록,
        거래처맵=거래처맵,
        현재필터=상태,
    )


# ---------- 등록 ----------
@견적_bp.route("/등록", methods=["GET", "POST"])
def create_견적():
    db = get_session()

    거래처목록 = db.query(거래처).filter(거래처.거래상태 == "활성").order_by(거래처.상호).all()
    if not 거래처목록:
        db.close()
        return render_template("견적/no_거래처.html")

    인쇄물종류목록 = db.query(인쇄물종류).order_by(인쇄물종류.대분류, 인쇄물종류.세부종류).all()

    if request.method == "POST":
        new = 견적(
            거래처id=_parse_int(request.form.get("거래처id")),
            인쇄물종류id=_parse_int(request.form.get("인쇄물종류id")),
            인쇄물명=request.form.get("인쇄물명") or None,
            수량=_parse_int(request.form.get("수량")),
            견적금액=_parse_float(request.form.get("견적금액")),
            견적일=_parse_date(request.form.get("견적일")) or date.today(),
            유효기간=_parse_date(request.form.get("유효기간")),
            담당자=request.form.get("담당자") or None,
            수주여부=request.form.get("수주여부") or "미확정",
            파일경로=request.form.get("파일경로") or None,
            비고=request.form.get("비고") or None,
        )
        db.add(new)
        db.flush()

        # 수주확정이면 작업 자동 생성
        if new.수주여부 == "수주확정":
            _작업_자동생성(db, new)

        db.commit()
        견적_id = new.id
        db.close()
        return redirect(url_for("견적.detail_견적", quote_id=견적_id))

    db.close()
    return render_template(
        "견적/form.html",
        견적=None,
        거래처목록=거래처목록,
        인쇄물종류목록=인쇄물종류목록,
        오늘=date.today().isoformat(),
    )


# ---------- 상세 / 수정 ----------
@견적_bp.route("/<int:quote_id>", methods=["GET", "POST"])
def detail_견적(quote_id):
    db = get_session()
    obj = db.get(견적, quote_id)
    if not obj:
        db.close()
        return "견적을 찾을 수 없습니다.", 404

    거래처목록 = db.query(거래처).order_by(거래처.상호).all()
    인쇄물종류목록 = db.query(인쇄물종류).order_by(인쇄물종류.대분류, 인쇄물종류.세부종류).all()

    if request.method == "POST":
        이전상태 = obj.수주여부
        obj.거래처id = _parse_int(request.form.get("거래처id"))
        obj.인쇄물종류id = _parse_int(request.form.get("인쇄물종류id"))
        obj.인쇄물명 = request.form.get("인쇄물명") or None
        obj.수량 = _parse_int(request.form.get("수량"))
        obj.견적금액 = _parse_float(request.form.get("견적금액"))
        obj.견적일 = _parse_date(request.form.get("견적일"))
        obj.유효기간 = _parse_date(request.form.get("유효기간"))
        obj.담당자 = request.form.get("담당자") or None
        obj.수주여부 = request.form.get("수주여부") or "미확정"
        obj.파일경로 = request.form.get("파일경로") or None
        obj.비고 = request.form.get("비고") or None

        # 미확정/취소 → 수주확정 으로 전환되었고, 아직 작업이 없으면 자동 생성
        if obj.수주여부 == "수주확정" and 이전상태 != "수주확정":
            기존작업 = db.query(작업).filter(작업.견적id == obj.id).first()
            if not 기존작업:
                _작업_자동생성(db, obj)

        db.commit()
        db.close()
        return redirect(url_for("견적.list_견적"))

    거래처맵 = {c.id: c.상호 for c in 거래처목록}
    db.close()
    return render_template(
        "견적/form.html",
        견적=obj,
        거래처목록=거래처목록,
        인쇄물종류목록=인쇄물종류목록,
        거래처맵=거래처맵,
        오늘=date.today().isoformat(),
    )


# ---------- 견적서 출력 ----------
@견적_bp.route("/<int:quote_id>/출력")
def print_견적(quote_id):
    db = get_session()
    obj = db.get(견적, quote_id)
    if not obj:
        db.close()
        return "견적을 찾을 수 없습니다.", 404

    고객 = db.get(거래처, obj.거래처id) if obj.거래처id else None
    종류 = db.get(인쇄물종류, obj.인쇄물종류id) if obj.인쇄물종류id else None
    db.close()

    회사정보 = {
        "상호": "AutoPress",
        "주소": "대구광역시 중구 달구벌대로 000",
        "전화": "053-000-0000",
        "이메일": "info@autopress.kr",
    }

    할인율 = (고객.할인율 or 0.0) if 고객 else 0.0
    공급가 = obj.견적금액 or 0
    # 저장된 견적금액은 이미 할인 반영분으로 가정 — 역산해서 원금액 표시
    if 할인율 and 할인율 > 0 and 공급가:
        원금액 = round(공급가 / (1 - 할인율 / 100))
        할인금액 = 원금액 - 공급가
    else:
        원금액 = 공급가
        할인금액 = 0
    부가세 = round(공급가 * 0.1)
    합계 = 공급가 + 부가세

    return render_template(
        "견적/print.html",
        견적=obj,
        거래처=고객,
        인쇄물종류=종류,
        회사=회사정보,
        원금액=원금액,
        할인율=할인율,
        할인금액=할인금액,
        공급가=공급가,
        부가세=부가세,
        합계=합계,
    )


# ---------- 삭제 ----------
@견적_bp.route("/<int:quote_id>/삭제", methods=["POST"])
def delete_견적(quote_id):
    db = get_session()
    obj = db.get(견적, quote_id)
    if obj:
        db.delete(obj)
        db.commit()
    db.close()
    return redirect(url_for("견적.list_견적"))


# ---------- 헬퍼: 견적 → 작업 자동 생성 ----------
def _작업_자동생성(db, 견적_obj):
    새작업 = 작업(
        견적id=견적_obj.id,
        거래처id=견적_obj.거래처id,
        인쇄물종류id=견적_obj.인쇄물종류id,
        인쇄물명=견적_obj.인쇄물명,
        수량=견적_obj.수량,
        작업금액=견적_obj.견적금액,
        담당자=견적_obj.담당자,
        접수일=date.today(),
        납기일=견적_obj.유효기간,
        작업상태="접수",
        비고=f"견적 #{견적_obj.id} 자동 생성",
    )
    db.add(새작업)
