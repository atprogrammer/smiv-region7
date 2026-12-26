import os
import json
import shutil
import subprocess
import logging
from datetime import date
import docx
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from app.config import settings

logger = logging.getLogger(__name__)

THAI_MONTHS = [
    "",
    "มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน",
    "พฤษภาคม", "มิถุนายน", "กรกฎาคม", "สิงหาคม",
    "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"
]

FONT_NAME = "TH SarabunIT๙"
FONT_SIZE_BODY = 16
FONT_SIZE_SUB = 14


def _parse_list(val):
    if not val:
        return []
    if isinstance(val, list):
        return val
    if isinstance(val, str):
        try:
            parsed = json.loads(val)
            return parsed if isinstance(parsed, list) else []
        except Exception:
            return []
    return []


def _parse_dict(val):
    if not val:
        return {}
    if isinstance(val, dict):
        return val
    if isinstance(val, str):
        try:
            parsed = json.loads(val)
            return parsed if isinstance(parsed, dict) else {}
        except Exception:
            return {}
    return {}


def cb(checked: bool) -> str:
    return "☑" if checked else "☐"


def format_thai_date(d: date, time_str: str = "") -> str:
    if not d:
        return "วันที่...........เดือน...........พ.ศ. .......... เวลา............น."
    thai_year = d.year + 543
    month_name = THAI_MONTHS[d.month]
    time_display = f"{time_str} น." if time_str else "............น."
    return f"วันที่ {d.day} เดือน {month_name} พ.ศ. {thai_year} เวลา {time_display}"


def set_sdt_checkbox(sdt, checked: bool):
    """Sets checkbox state in Word OpenXML SDT element safely without namespace issues."""
    for cb_node in sdt.xpath('.//*[local-name()="checkbox"]'):
        for chk in cb_node.xpath('./*[local-name()="checked"]'):
            chk.set("{http://schemas.microsoft.com/office/word/2010/wordml}val", "1" if checked else "0")
    for t in sdt.xpath('.//*[local-name()="t"]'):
        t.text = "☑" if checked else "☐"


def _set_run_font(run, font_name=FONT_NAME, font_size=FONT_SIZE_BODY, bold=False):
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.bold = bold
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    rFonts.set(qn("w:cs"), font_name)


def _replace_para_text(p, text: str, font_size=FONT_SIZE_BODY, bold=False):
    """Replaces paragraph text while preserving any floating drawings/textboxes."""
    # Preserve drawing/pict/AlternateContent elements if present
    preserved = []
    for child in list(p._p):
        tag = child.tag.split("}")[-1]
        if tag == "pPr":
            continue
        if child.xpath('.//*[local-name()="txbxContent"]') or tag == "AlternateContent":
            preserved.append(child)
        p._p.remove(child)

    run = p.add_run(text or "")
    _set_run_font(run, FONT_NAME, font_size, bold=bold)
    for elem in preserved:
        p._p.append(elem)
    return p


def _set_cell_lines(cell, lines, font_size=FONT_SIZE_BODY):
    """Sets multiple lines in a table cell cleanly, preserving any floating textboxes."""
    preserved = []
    for p in cell.paragraphs:
        for child in list(p._p):
            tag = child.tag.split("}")[-1]
            if child.xpath('.//*[local-name()="txbxContent"]') or tag == "AlternateContent":
                preserved.append(child)

    # Clear extra paragraphs
    for p in list(cell.paragraphs)[1:]:
        p._element.getparent().remove(p._element)

    for idx, item in enumerate(lines):
        if isinstance(item, tuple):
            txt, is_bold, fsize = item
        else:
            txt, is_bold, fsize = str(item), False, font_size
        p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1)
        _replace_para_text(p, txt, font_size=fsize, bold=is_bold)

    if preserved and len(cell.paragraphs) > 0:
        for elem in preserved:
            cell.paragraphs[-1]._p.append(elem)


def _fill_dots(template_prefix: str, value: str, min_dots: int = 30) -> str:
    val = (value or "").strip()
    if val:
        return f"{template_prefix} {val}"
    return f"{template_prefix}{'.' * min_dots}"


class DocumentService:
    def __init__(self):
        self.template_path = settings.MASTER_TEMPLATE_PATH
        self.fonts_dir = settings.FONTS_DIR

    def generate_docx(self, incident, output_path: str) -> str:
        """Fills 11-section incident data into the master docx template with 100% parity."""
        if not os.path.exists(self.template_path):
            raise FileNotFoundError(f"Master template not found at {self.template_path}")

        doc = docx.Document(self.template_path)

        # --- 0. Defensive document hygiene ---
        for ind in doc.element.xpath('.//w:ind'):
            right = ind.get(qn("w:right"))
            if right and int(right) < 0:
                ind.attrib.pop(qn("w:right"), None)

        def set_cant_split(row_elem):
            trPr = row_elem._tr.get_or_add_trPr()
            if not trPr.xpath("./w:cantSplit"):
                trPr.append(OxmlElement("w:cantSplit"))

        for t in doc.tables:
            for r in t.rows:
                set_cant_split(r)
                for c in r.cells:
                    for it in c.tables:
                        for itr in it.rows:
                            set_cant_split(itr)

        # --- Header Paragraphs ---
        if len(doc.paragraphs) > 0:
            title_val = (incident.title or "").strip()
            _replace_para_text(
                doc.paragraphs[0],
                f"สถานการณ์ {title_val}" if title_val else "สถานการณ์................................................................................................................",
                font_size=18,
                bold=True,
            )

        if len(doc.paragraphs) > 1:
            prov = (incident.province or "").strip() or "............................"
            reg = (incident.health_region or "เขตสุขภาพที่ 7").strip()
            _replace_para_text(
                doc.paragraphs[1],
                f"ที่จังหวัด {prov}      เขตสุขภาพ {reg}",
                font_size=18,
                bold=False,
            )

        if not doc.tables:
            doc.save(output_path)
            return output_path

        table = doc.tables[0]

        # --- Row 0: 1. วันเวลาที่เกิดเหตุ ---
        if len(table.rows) > 0:
            _set_cell_lines(
                table.rows[0].cells[1],
                [format_thai_date(incident.incident_date, incident.incident_time or "")],
            )

        # --- Row 1: 2. สถานที่เกิดเหตุ ---
        if len(table.rows) > 1:
            _set_cell_lines(table.rows[1].cells[1], [incident.incident_location or ""])

        # --- Row 2: 3. รายงานข้อเท็จจริง ---
        if len(table.rows) > 2:
            fact_text = (incident.investigation_report or "").strip() or (incident.characteristics or "").strip()
            _set_cell_lines(table.rows[2].cells[1], [fact_text])

        # --- Row 3: 4. ตรวจสอบข้อเท็จจริง (Nested Table 7x3) ---
        if len(table.rows) > 3:
            c4 = table.rows[3].cells[1]
            if c4.tables:
                nt = c4.tables[0]
                trs = nt._tbl.xpath("./w:tr")
                htype = (getattr(incident, "perp_history_type", "") or "").strip()
                hosp = (getattr(incident, "psych_hospital_name", "") or "").strip()
                diag = (getattr(incident, "psych_diagnosis_code", "") or "").strip() or (getattr(incident, "psych_history_f_diagnosis", "") or "").strip()
                tstat = (getattr(incident, "psych_treatment_status", "") or "").strip()
                f10 = (getattr(incident, "psych_substance_f10_f19", "") or "").strip()
                sub_types = _parse_list(getattr(incident, "psych_substance_types", None))
                sub_other = (getattr(incident, "psych_substance_other", "") or "").strip()
                insuff = (getattr(incident, "psych_insufficient_reason", "") or "").strip()
                v1 = bool(getattr(incident, "psych_history_smiv_v1", False))
                v2 = bool(getattr(incident, "psych_history_smiv_v2", False))
                v3 = bool(getattr(incident, "psych_history_smiv_v3", False))
                v4 = bool(getattr(incident, "psych_history_smiv_v4", False))

                # TR[2]: psych_only
                if len(trs) > 2:
                    is_p = htype == "psych_only"
                    row_sdts = trs[2].xpath("./w:sdt")
                    if row_sdts:
                        set_sdt_checkbox(row_sdts[0], is_p)
                    tcs = trs[2].xpath("./w:tc")
                    if len(tcs) >= 2:
                        # Update right cell paragraphs
                        ps = tcs[1].xpath("./w:p")
                        right_cell = docx.table._Cell(tcs[1], nt)
                        _set_cell_lines(
                            right_cell,
                            [
                                _fill_dots("สถานพยาบาล/หน่วยงาน", hosp if is_p else "", 45),
                                _fill_dots("รหัสวินิจฉัยโรค", diag if is_p else "", 50),
                                f"สถานะการรักษา  {cb(is_p and tstat == 'continuous')} รักษาต่อเนื่อง   {cb(is_p and tstat == 'discontinued')} ขาดยา/ไม่มาตามนัด",
                                f"ผลการประเมิน (SMI-V)  {cb(is_p and v1)} V1   {cb(is_p and v2)} V2   {cb(is_p and v3)} V3   {cb(is_p and v4)} V4",
                            ],
                            font_size=14,
                        )

                # TR[3]: psych_and_substance
                if len(trs) > 3:
                    is_ps = htype == "psych_and_substance"
                    row_sdts = trs[3].xpath("./w:sdt")
                    if row_sdts:
                        set_sdt_checkbox(row_sdts[0], is_ps)
                    tcs = trs[3].xpath("./w:tc")
                    if len(tcs) >= 2:
                        right_cell = docx.table._Cell(tcs[1], nt)
                        other_txt = f" {sub_other}" if (is_ps and "other" in sub_types and sub_other) else "........................"
                        _set_cell_lines(
                            right_cell,
                            [
                                ("การวินิจฉัยความผิดปกติจากการใช้สารเสพติด", True, 14),
                                f"{cb(is_ps and f10 == 'has_f10_f19')} ได้รับรหัสวินิจฉัย F10–F19",
                                f"{cb(is_ps and f10 == 'no_f10_f19')} ไม่ได้รับรหัสวินิจฉัย F10–F19",
                                _fill_dots("สถานพยาบาล/หน่วยงาน", hosp if is_ps else "", 45),
                                _fill_dots("รหัสวินิจฉัยโรค", diag if is_ps else "", 50),
                                f"สถานะการรักษา  {cb(is_ps and tstat == 'continuous')} รักษาต่อเนื่อง   {cb(is_ps and tstat == 'discontinued')} ขาดยา/ไม่มาตามนัด",
                                ("ประเภทสารเสพติด (เลือกได้มากกว่า 1 ข้อ)", True, 14),
                                f"{cb(is_ps and 'yaba_ice' in sub_types)} ยาบ้า/ไอซ์   {cb(is_ps and 'cannabis' in sub_types)} กัญชา   {cb(is_ps and 'kratom' in sub_types)} กระท่อม   {cb(is_ps and 'other' in sub_types)} อื่น ๆ ระบุ{other_txt}",
                                f"ผลการประเมิน (SMI-V)  {cb(is_ps and v1)} V1   {cb(is_ps and v2)} V2   {cb(is_ps and v3)} V3   {cb(is_ps and v4)} V4",
                            ],
                            font_size=14,
                        )

                # TR[4]: substance_only
                if len(trs) > 4:
                    is_s = htype == "substance_only"
                    row_sdts = trs[4].xpath("./w:sdt")
                    if row_sdts:
                        set_sdt_checkbox(row_sdts[0], is_s)
                    tcs = trs[4].xpath("./w:tc")
                    if len(tcs) >= 2:
                        right_cell = docx.table._Cell(tcs[1], nt)
                        _set_cell_lines(
                            right_cell,
                            [_fill_dots("สถานพยาบาล/หน่วยงาน", hosp if is_s else "", 45)],
                            font_size=14,
                        )

                # TR[6]: new_substance_user / no_history / insufficient_info
                if len(trs) > 6:
                    tcs = trs[6].xpath("./w:tc")
                    if tcs:
                        b_cell = docx.table._Cell(tcs[0], nt)
                        insuff_txt = f" {insuff}" if (htype == "insufficient_info" and insuff) else "................................................................................"
                        _set_cell_lines(
                            b_cell,
                            [
                                f"{cb(htype == 'new_substance_user')} ผู้ใช้ยา/สารเสพติดรายใหม่        {cb(htype == 'no_history')} ไม่พบประวัติการเจ็บป่วยทางจิตเวชและการใช้สารเสพติด",
                                f"{cb(htype == 'insufficient_info')} ข้อมูลไม่เพียงพอต่อการตรวจสอบ เนื่องจาก{insuff_txt}",
                            ],
                            font_size=14,
                        )

        # --- Row 4: 5. ปัจจัยเกี่ยวข้องที่กระตุ้นต่อการก่อเหตุความรุนแรง ---
        if len(table.rows) > 4:
            tf = _parse_list(getattr(incident, "trigger_factors", None))
            tf_other = (getattr(incident, "trigger_factors_other", "") or "").strip()
            other_disp = f" {tf_other}" if ("other" in tf and tf_other) else "........................................................................"
            _set_cell_lines(
                table.rows[4].cells[1],
                [
                    ("ปัจจัยเกี่ยวข้องที่กระตุ้นต่อการก่อเหตุความรุนแรง (สามารถเลือกได้มากกว่า 1 ข้อ)", True, 15),
                    f"{cb('substance' in tf)} ใช้สารเสพติด          {cb('family_conflict' in tf)} ปัญหาความสัมพันธ์ในครอบครัว     {cb('stress' in tf)} ความเครียด / ความกดดัน",
                    f"{cb('debt_economy' in tf)} ปัญหาหนี้สิน / เศรษฐกิจ   {cb('school_violence' in tf)} ความรุนแรงในสถานศึกษา      {cb('quarrel' in tf)} การทะเลาะวิวาท / ความขัดแย้ง",
                    f"{cb('unknown' in tf)} ไม่สามารถระบุได้       {cb('other' in tf)} อื่น ๆ โปรดระบุ{other_disp}",
                ],
                font_size=15,
            )

        # --- Row 5: 6. 5 สัญญาณเตือน ---
        if len(table.rows) > 5:
            ws = _parse_list(getattr(incident, "warning_signs", None))
            _set_cell_lines(
                table.rows[5].cells[1],
                [
                    ("5 สัญญาณเตือน (สามารถเลือกได้มากกว่า 1 ข้อ)", True, 15),
                    f"{cb('insomnia' in ws)} ไม่หลับไม่นอน       {cb('pacing' in ws)} เดินไปเดินมา       {cb('talking_alone' in ws)} พูดจาคนเดียว       {cb('irritable' in ws)} หงุดหงิดฉุนเฉียว",
                    f"{cb('paranoid' in ws)} เที่ยวหวาดระแวง      {cb('none' in ws)} ไม่พบ 5 สัญญาณเตือน",
                ],
                font_size=15,
            )

        # --- Row 6: 7. การช่วยเหลือที่ดำเนินการแล้ว (ผู้ก่อเหตุ) ---
        if len(table.rows) > 6:
            pstat = (getattr(incident, "perp_assist_status", "") or "").strip()
            can_a = pstat == "can_assist"
            cannot_a = pstat == "cannot_assist"
            p_treat = bool(getattr(incident, "perp_assist_treatment", False)) and can_a
            p_hosp = (getattr(incident, "perp_assist_hospital", "") or "").strip() if p_treat else ""
            p_diag = (getattr(incident, "perp_assist_diagnosis", "") or "").strip() if p_treat else ""
            pv1 = bool(getattr(incident, "perp_assist_smiv_v1", False)) and p_treat
            pv2 = bool(getattr(incident, "perp_assist_smiv_v2", False)) and p_treat
            pv3 = bool(getattr(incident, "perp_assist_smiv_v3", False)) and p_treat
            pv4 = bool(getattr(incident, "perp_assist_smiv_v4", False)) and p_treat
            p_oth = bool(getattr(incident, "perp_assist_other", False)) and can_a
            p_oth_d = (getattr(incident, "perp_assist_other_detail", "") or "").strip() if p_oth else ""
            reasons = _parse_list(getattr(incident, "perp_cannot_assist_reasons", None)) if cannot_a else []

            hosp_str = f" {p_hosp}" if p_hosp else "......................................................"
            diag_str = f" {p_diag}" if p_diag else "..........................."
            oth_str = f" {p_oth_d}" if p_oth_d else "...................................................................................."

            _set_cell_lines(
                table.rows[6].cells[1],
                [
                    ("การช่วยเหลือและผลการประเมินทางจิตเวชของผู้ก่อเหตุจากเหตุการณ์ครั้งนี้", True, 15),
                    f"  {cb(can_a)} กรณีสามารถให้การช่วยเหลือได้",
                    f"      {cb(p_treat)} เข้าสู่กระบวนการบำบัดรักษา โปรดระบุสถานพยาบาล/หน่วยงาน{hosp_str}",
                    f"          รหัสวินิจฉัยโรคจากการรักษาครั้งนี้{diag_str} ผลการประเมิน (SMI-V) {cb(pv1)} V1  {cb(pv2)} V2  {cb(pv3)} V3  {cb(pv4)} V4",
                    f"      {cb(p_oth)} การช่วยเหลืออื่น ๆ ระบุ{oth_str}",
                    f"  {cb(cannot_a)} กรณีไม่สามารถให้การช่วยเหลือได้",
                    f"      {cb('deceased' in reasons)} ผู้ก่อเหตุเสียชีวิต   {cb('legal_process' in reasons)} เข้าสู่กระบวนการทางกฎหมาย   {cb('refused' in reasons)} ปฏิเสธการช่วยเหลือ   {cb('insufficient_info' in reasons)} ข้อมูลไม่เพียงพอ",
                ],
                font_size=15,
            )

        # --- Row 7: 8. แผนการติดตามดูแลและดำเนินงานต่อเนื่อง ---
        if len(table.rows) > 7:
            fp = _parse_list(getattr(incident, "followup_plans", None))
            fp_other = (getattr(incident, "followup_plans_other", "") or "").strip()
            fp_oth_str = f" {fp_other}" if ("other" in fp and fp_other) else "................................................"
            _set_cell_lines(
                table.rows[7].cells[1],
                [
                    ("แผนการติดตามดูแลผู้ก่อเหตุ (เลือกได้มากกว่า 1 ข้อ)", True, 15),
                    f"{cb('medication_monitoring' in fp)} ติดตามการรักษา การรับประทานยา และประเมินอาการทางจิตเวชอย่างต่อเนื่อง",
                    f"{cb('home_visit' in fp)} ประสานหน่วยงานและเครือข่ายในพื้นที่ติดตามเยี่ยมบ้านและประเมินความเสี่ยงต่อการก่อเหตุความรุนแรงซ้ำ",
                    f"{cb('detention_care' in fp)} ประสานการดูแลรักษาผู้ก่อเหตุระหว่างการควบคุมตัวหรือคุมขัง",
                    f"{cb('other' in fp)} การช่วยเหลืออื่น ๆ{fp_oth_str}",
                ],
                font_size=15,
            )

        # --- Row 8: 9. ผลกระทบจากสถานการณ์ (Nested Table 7x9) ---
        if len(table.rows) > 8:
            c9 = table.rows[8].cells[1]
            has_imp = bool(getattr(incident, "has_impact", False))
            if len(c9.paragraphs) > 0:
                _replace_para_text(
                    c9.paragraphs[0],
                    f"ผลกระทบจากสถานการณ์   {cb(not has_imp)} ไม่มี   {cb(has_imp)} มี (โปรดระบุจำนวนผู้ได้รับผลกระทบ)",
                    font_size=15,
                    bold=True,
                )

            if c9.tables:
                imp_tbl = c9.tables[0]
                matrix = _parse_dict(getattr(incident, "impact_matrix", None))
                row_keys = ["dmh_staff", "other_officer", "public", "perpetrator"]
                col_keys = ["dead", "injured", "hospital_treat", "observe", "dc", "admit", "refer", "total"]
                col_totals = [0] * len(col_keys)

                for r_offset, r_key in enumerate(row_keys):
                    row_idx = r_offset + 1
                    if row_idx >= len(imp_tbl.rows):
                        break
                    r_data = matrix.get(r_key, {}) if isinstance(matrix.get(r_key), dict) else {}
                    for c_offset, c_key in enumerate(col_keys):
                        val = int(r_data.get(c_key, 0) or 0) if has_imp else 0
                        col_totals[c_offset] += val
                        cell = imp_tbl.rows[row_idx].cells[c_offset + 1]
                        _set_cell_lines(cell, [str(val) if val > 0 else "-"], font_size=14)
                        cell.paragraphs[0].alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.CENTER

                # Row 5: รวมทั้งหมด
                if len(imp_tbl.rows) > 5:
                    for c_offset, tot_val in enumerate(col_totals):
                        cell = imp_tbl.rows[5].cells[c_offset + 1]
                        _set_cell_lines(cell, [(str(tot_val) if tot_val > 0 else "-", True, 14)], font_size=14)
                        cell.paragraphs[0].alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.CENTER

                # Row 6: Refer hospital
                if len(imp_tbl.rows) > 6:
                    ref_hosp = (getattr(incident, "impact_refer_hospital", "") or "").strip()
                    ref_txt = f"กรณีมีการส่งต่อ (Refer): โปรดระบุชื่อสถานพยาบาลที่รับการส่งต่อ {ref_hosp}" if ref_hosp else "กรณีมีการส่งต่อ (Refer): โปรดระบุชื่อสถานพยาบาลที่รับการส่งต่อ ........................................................."
                    _set_cell_lines(imp_tbl.rows[6].cells[0], [ref_txt], font_size=14)

        # --- Row 9: 10. การช่วยเหลือที่ดำเนินการแล้ว (ผู้ได้รับผลกระทบ) ---
        if len(table.rows) > 9:
            aa = _parse_list(getattr(incident, "affected_assists", None))
            aa_oth = (getattr(incident, "affected_assist_other", "") or "").strip()
            aa_can = (getattr(incident, "affected_cannot_assist_reason", "") or "").strip()
            oth_disp = f" {aa_oth}" if ("other" in aa and aa_oth) else "...................................."
            can_disp = f" {aa_can}" if ("cannot_assist" in aa and aa_can) else "..............................................."
            _set_cell_lines(
                table.rows[9].cells[1],
                [
                    ("10. การช่วยเหลือผู้ได้รับผลกระทบ (เลือกได้มากกว่า 1 ข้อ)", True, 15),
                    f"{cb('mental_assessment' in aa)} ประเมินสุขภาพจิตเบื้องต้น               {cb('pfa' in aa)} ให้การช่วยเหลือด้านจิตใจ/ปฐมพยาบาลทางใจ",
                    f"{cb('counseling' in aa)} ให้คำปรึกษาด้านสุขภาพจิต              {cb('refer_mental' in aa)} ส่งต่อเพื่อรับการรักษาด้านสุขภาพจิต",
                    f"{cb('other' in aa)} การช่วยเหลืออื่น ๆ{oth_disp}   {cb('cannot_assist' in aa)} กรณีช่วยเหลือไม่ได้เนื่องจาก{can_disp}",
                ],
                font_size=15,
            )

        # --- Row 10: 11. หน่วยงานที่ร่วมดำเนินการและประสานงาน ---
        if len(table.rows) > 10:
            ca = _parse_dict(getattr(incident, "coordinating_agencies", None))

            def ag(key, label, dots=18):
                item = ca.get(key, {}) if isinstance(ca.get(key), dict) else {}
                chk = bool(item.get("checked", False))
                det = (item.get("detail", "") or "").strip()
                suffix = f" {det}" if (chk and det) else ("." * dots)
                return f"{cb(chk)} {label} ระบุ{suffix}"

            _set_cell_lines(
                table.rows[10].cells[1],
                [
                    ("หน่วยงานที่ร่วมดำเนินการและประสานงาน", True, 15),
                    f"{ag('mcatt', 'ทีม MCATT', 16)}    {ag('smiv', 'ทีม SMI-V', 14)}    {ag('ssj', 'สำนักงานสาธารณสุขจังหวัด', 12)}",
                    f"{ag('hospital', 'โรงพยาบาล/หน่วยบริการสาธารณสุข', 20)}       {ag('other', 'หน่วยงานอื่น ๆ', 18)}",
                ],
                font_size=15,
            )

        # --- Floating Textboxes: ผู้รายงาน / หน่วยงาน / โทรศัพท์ ---
        rep_name = (getattr(incident, "reporter_name", "") or "").strip()
        rep_agency = (getattr(incident, "reporter_agency", "") or "").strip()
        rep_phone = (getattr(incident, "reporter_phone", "") or "").strip()
        for txbx in doc.element.xpath('.//*[local-name()="txbxContent"]'):
            ps = txbx.xpath('./*[local-name()="p"]')
            lines_tx = [
                f"ผู้รายงาน {rep_name}" if rep_name else "ผู้รายงาน …………………………………………………………………………",
                f"หน่วยงาน {rep_agency}" if rep_agency else "หน่วยงาน …………………………………………………………………………",
                f"โทรศัพท์ {rep_phone}" if rep_phone else "โทรศัพท์ ………………………………………………………………………….",
            ]
            for idx, txt in enumerate(lines_tx):
                if idx < len(ps):
                    p_obj = docx.text.paragraph.Paragraph(ps[idx], doc)
                    _replace_para_text(p_obj, txt, font_size=16, bold=False)

        doc.save(output_path)
        return output_path

    def convert_docx_to_pdf(self, docx_path: str, output_pdf_path: str) -> str:
        """Converts DOCX to PDF using LibreOffice Headless CLI (100% template match) with ReportLab fallback."""
        soffice_cmd = shutil.which("soffice") or shutil.which("libreoffice")
        if soffice_cmd:
            try:
                out_dir = os.path.dirname(output_pdf_path)
                cmd = [
                    soffice_cmd,
                    "--headless",
                    "--convert-to",
                    "pdf",
                    "--outdir",
                    out_dir,
                    docx_path,
                ]
                logger.info(f"Running LibreOffice conversion: {' '.join(cmd)}")
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                if result.returncode == 0:
                    expected_pdf = os.path.splitext(docx_path)[0] + ".pdf"
                    if os.path.exists(expected_pdf):
                        if expected_pdf != output_pdf_path:
                            shutil.move(expected_pdf, output_pdf_path)
                        return output_pdf_path
                logger.warning(f"LibreOffice failed: {result.stderr}")
            except Exception as e:
                logger.error(f"LibreOffice exception: {e}")

        logger.info("Falling back to ReportLab Thai PDF generator")
        return self._generate_pdf_reportlab(docx_path, output_pdf_path)

    def _generate_pdf_reportlab(self, docx_path: str, output_pdf_path: str) -> str:
        """Fallback ReportLab PDF generator using TH Sarabun New TTF fonts."""
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont

        reg_font = os.path.join(self.fonts_dir, "THSarabunNew.ttf")
        bold_font = os.path.join(self.fonts_dir, "THSarabunNew Bold.ttf")

        font_name = "Helvetica"
        font_name_bold = "Helvetica-Bold"
        if os.path.exists(reg_font):
            try:
                pdfmetrics.registerFont(TTFont("THSarabun", reg_font))
                font_name = "THSarabun"
            except Exception:
                pass
        if os.path.exists(bold_font):
            try:
                pdfmetrics.registerFont(TTFont("THSarabun-Bold", bold_font))
                font_name_bold = "THSarabun-Bold"
            except Exception:
                font_name_bold = font_name

        doc = docx.Document(docx_path)
        pdf = SimpleDocTemplate(
            output_pdf_path,
            pagesize=A4,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle("ThaiTitle", parent=styles["Normal"], fontName=font_name_bold, fontSize=18, leading=22, alignment=1)
        sub_style = ParagraphStyle("ThaiSub", parent=styles["Normal"], fontName=font_name, fontSize=16, leading=20, alignment=1)
        cell_bold = ParagraphStyle("CellBold", parent=styles["Normal"], fontName=font_name_bold, fontSize=13, leading=16)
        cell_normal = ParagraphStyle("CellNormal", parent=styles["Normal"], fontName=font_name, fontSize=13, leading=16)

        elements = []
        if len(doc.paragraphs) > 0 and doc.paragraphs[0].text.strip():
            elements.append(Paragraph(doc.paragraphs[0].text, title_style))
            elements.append(Spacer(1, 4))
        if len(doc.paragraphs) > 1 and doc.paragraphs[1].text.strip():
            elements.append(Paragraph(doc.paragraphs[1].text, sub_style))
            elements.append(Spacer(1, 10))

        t = doc.tables[0]
        table_data = []
        for row in t.rows:
            c0_text = row.cells[0].text.strip().replace("\n", "<br/>")
            c1_parts = [p.text.strip() for p in row.cells[1].paragraphs if p.text.strip()]
            for nt in row.cells[1].tables:
                for nr in nt.rows:
                    vals = [nc.text.strip().replace("\n", " ") for nc in nr.cells if nc.text.strip()]
                    if vals:
                        c1_parts.append(" | ".join(dict.fromkeys(vals)))
            c1_text = "<br/>".join(c1_parts)
            table_data.append([
                Paragraph(c0_text or " ", cell_bold),
                Paragraph(c1_text or " ", cell_normal),
            ])

        pdf_table = Table(table_data, colWidths=[130, 393])
        pdf_table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]))
        elements.append(pdf_table)
        pdf.build(elements)
        return output_pdf_path


document_service = DocumentService()
