#!/usr/bin/env python3
"""Sync an English SOW Markdown file into a formatted Google Doc copied from the official template.

Usage:
    python3 sync_sow_to_gdoc.py SOW_Agentlive_GCP_PSF_EN.md --folder-id 1nH--7yMm6B52cDLNPbgYN2MsPNurw7NM
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

DEFAULT_TEMPLATE_ID = "1qp5KyZs1RYWZwt1I6-EuAmrnqOTU1Ked2uQBkoDrNBw"


def run_gws(args: list[str], stdin_json: dict | None = None) -> dict[str, Any]:
    """Execute a gws CLI command and return parsed JSON output."""
    cmd = ["gws", *args]
    if stdin_json is not None:
        cmd.extend(["--json", json.dumps(stdin_json, ensure_ascii=False)])
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(
            f"gws command failed ({res.returncode}): {' '.join(cmd[:4])}\n"
            f"STDOUT: {res.stdout}\nSTDERR: {res.stderr}"
        )
    if not res.stdout.strip():
        return {}
    return json.loads(res.stdout)


def clean_md_inline(text: str) -> str:
    """Strip common Markdown inline formatting while keeping readable text."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = text.replace("<br>", " ").replace("<br/>", " ")
    # Convert simple LaTeX display/inline math like $$20,000 \div 8\% = \$250,000 \text{ USD}$$
    text = re.sub(r"\$\$([^$]+)\$\$", lambda m: _clean_latex(m.group(1)), text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _clean_latex(expr: str) -> str:
    expr = expr.replace(r"\div", "/").replace(r"\%", "%").replace(r"\$", "$")
    expr = re.sub(r"\\text\{([^}]*)\}", r"\1", expr)
    return expr.strip()


def parse_md_table(lines: list[str]) -> list[list[str]]:
    """Parse markdown table lines into a 2D list of cleaned cell strings (excluding separator)."""
    rows: list[list[str]] = []
    for line in lines:
        s = line.strip()
        if not s.startswith("|"):
            continue
        # Skip separator row like | :--- | :--- |
        if re.match(r"^\|[\s:\-|]+\|$", s):
            continue
        cells = [clean_md_inline(c.strip()) for c in s.strip("|").split("|")]
        rows.append(cells)
    return rows


def parse_sow_markdown(md_path: Path) -> dict[str, Any]:
    """Parse an English SOW Markdown file into structured metadata, sections, lists, tables, and image."""
    raw = md_path.read_text(encoding="utf-8")
    lines = raw.splitlines()

    meta: dict[str, str] = {}
    for line in lines[:25]:
        m = re.match(r"^\*\*([^*:]+):\*\*\s*(.+)$", line.strip())
        if m:
            meta[m.group(1).strip()] = clean_md_inline(m.group(2))

    # Split into sections by ## or ### headings
    sections: dict[str, list[str]] = {}
    current_key = "_preamble"
    sections[current_key] = []

    for line in lines:
        m2 = re.match(r"^##\s+(.+)$", line)
        m3 = re.match(r"^###\s+(.+)$", line)
        if m2:
            current_key = clean_md_inline(m2.group(1))
            sections[current_key] = []
        elif m3:
            current_key = clean_md_inline(m3.group(1))
            sections[current_key] = []
        else:
            sections[current_key].append(line)

    def find_section(prefix: str) -> list[str]:
        for k, v in sections.items():
            if k.lower().startswith(prefix.lower()):
                return v
        return []

    def extract_blocks(sec_lines: list[str]) -> dict[str, Any]:
        """Extract paragraphs, bullets, numbered items, tables, and image from section lines."""
        paragraphs: list[str] = []
        bullets: list[str] = []
        tables: list[list[list[str]]] = []
        image_path: str | None = None

        i = 0
        while i < len(sec_lines):
            line = sec_lines[i].strip()
            if not line or line == "---" or line == "<br>":
                i += 1
                continue

            # Skip fenced code blocks (e.g., ASCII architecture diagrams)
            if line.startswith("```"):
                i += 1
                while i < len(sec_lines) and not sec_lines[i].strip().startswith("```"):
                    i += 1
                i += 1
                continue

            # Image
            img_m = re.match(r"^!\[[^\]]*\]\(([^)]+)\)$", line)
            if img_m:
                image_path = img_m.group(1).strip()
                i += 1
                continue

            # Table
            if line.startswith("|"):
                tbl_lines = []
                while i < len(sec_lines) and sec_lines[i].strip().startswith("|"):
                    tbl_lines.append(sec_lines[i])
                    i += 1
                parsed = parse_md_table(tbl_lines)
                if len(parsed) > 1:
                    tables.append(parsed)
                continue

            # Bullet or numbered list item
            bm = re.match(r"^(?:[-*]|\d+\.)\s+(.+)$", line)
            if bm:
                item = bm.group(1)
                # Collect indented sub-bullets if any
                sub_items = []
                i += 1
                while i < len(sec_lines) and re.match(r"^\s{2,}[-*]\s+(.+)$", sec_lines[i]):
                    sub_m = re.match(r"^\s{2,}[-*]\s+(.+)$", sec_lines[i])
                    if sub_m:
                        sub_items.append(clean_md_inline(sub_m.group(1)))
                    i += 1
                full_item = clean_md_inline(item)
                if sub_items:
                    full_item += " (" + "; ".join(sub_items) + ")"
                bullets.append(full_item)
                continue

            # Sub-heading #### inside a section
            if line.startswith("####"):
                paragraphs.append(clean_md_inline(line.lstrip("#").strip()))
                i += 1
                continue

            # Regular paragraph (join consecutive non-empty prose lines, except key:value lines like Name:/Title:)
            if re.match(r"^(?:Name|Title|Signature|Date):", line):
                paragraphs.append(clean_md_inline(line))
                i += 1
                continue
            para_lines = [line]
            i += 1
            while i < len(sec_lines):
                nxt = sec_lines[i].strip()
                if (
                    not nxt
                    or nxt == "---"
                    or nxt == "<br>"
                    or nxt.startswith("|")
                    or nxt.startswith("#")
                    or re.match(r"^(?:[-*]|\d+\.)\s+", nxt)
                    or re.match(r"^!\[[^\]]*\]\(", nxt)
                    or re.match(r"^(?:Name|Title|Signature|Date):", nxt)
                ):
                    break
                para_lines.append(nxt)
                i += 1
            paragraphs.append(clean_md_inline(" ".join(para_lines)))

        return {
            "paragraphs": paragraphs,
            "bullets": bullets,
            "tables": tables,
            "image": image_path,
        }

    parsed_sections = {
        "executive_summary": extract_blocks(find_section("Executive Summary")),
        "project_overview": extract_blocks(find_section("Project Overview")),
        "project_objectives": extract_blocks(find_section("Project Objectives")),
        "1.1": extract_blocks(find_section("1.1")),
        "1.2": extract_blocks(find_section("1.2")),
        "2.1": extract_blocks(find_section("2.1")),
        "2.2": extract_blocks(find_section("2.2")),
        "2.3": extract_blocks(find_section("2.3")),
        "2.4": extract_blocks(find_section("2.4")),
        "3.1": extract_blocks(find_section("3.1")),
        "3.2": extract_blocks(find_section("3.2")),
        "3.3": extract_blocks(find_section("3.3")),
        "3.4": extract_blocks(find_section("3.4")),
        "4": extract_blocks(find_section("4.")),
        "5.1": extract_blocks(find_section("5.1")),
        "5.2": extract_blocks(find_section("5.2")),
        "5.3": extract_blocks(find_section("5.3")),
        "6": extract_blocks(find_section("6.")),
        "7": extract_blocks(find_section("7.")),
        "8": extract_blocks(find_section("8.")),
        "9.1": extract_blocks(find_section("9.1")),
        "9.2": extract_blocks(find_section("9.2")),
        "10": extract_blocks(find_section("10.")),
    }
    return {"meta": meta, "sections": parsed_sections}


def get_para_text(el: dict[str, Any]) -> str:
    """Return the plain text of a body paragraph element (excluding trailing newline)."""
    p = el.get("paragraph", {})
    txt = "".join(r.get("textRun", {}).get("content", "") for r in p.get("elements", []))
    return txt.rstrip("\n")


def find_tables(body: list[dict[str, Any]]) -> list[tuple[int, dict[str, Any]]]:
    """Return list of (body_index, table_element) in document order."""
    return [(i, el) for i, el in enumerate(body) if "table" in el]


def adapt_table_rows(md_table: list[list[str]], target_cols: int, table_idx: int) -> list[list[str]]:
    """Map Markdown table data rows (excluding header) to match the template's column count."""
    data_rows = md_table[1:] if len(md_table) > 1 else []
    adapted: list[list[str]] = []
    for row in data_rows:
        if table_idx == 6 and target_cols == 5 and len(row) == 4:
            # Template 8 Partner Roles has an empty spacer column at index 3
            adapted.append([row[0], row[1], row[2], "", row[3]])
        elif len(row) == target_cols:
            if table_idx == 5 and target_cols == 3:
                # 7 Timeline: keep only Week/Duration, strip parenthetical dates
                week_only = re.sub(r"\s*\([^)]*\d{2,4}[^)]*\)", "", row[1]).strip()
                adapted.append([row[0], week_only, row[2]])
            elif table_idx == 9 and target_cols == 2:
                # 9.1 Costs: keep only Cost value, strip parenthetical remarks
                cost_only = re.sub(r"\s*\([^)]*\)", "", row[1]).strip()
                adapted.append([row[0], cost_only])
            else:
                adapted.append(row)
        elif len(row) > target_cols:
            if target_cols == 2 and len(row) == 3:
                if table_idx == 1:
                    # 2.2 Non-Functional: [#, Title, Spec] -> [#, Title: Spec]
                    adapted.append([row[0], f"{row[1]}: {row[2]}"])
                elif table_idx == 4:
                    # 5.3 Risks: [Risk, Impact, Mitigation] -> [Risk (Impact), Mitigation]
                    adapted.append([f"{row[0]} ({row[1]})", row[2]])
                elif table_idx == 9:
                    # 9.1 Costs: [Item, Cost, Remarks] -> [Item, Cost] (no remarks)
                    cost_only = re.sub(r"\s*\([^)]*\)", "", row[1]).strip()
                    adapted.append([row[0], cost_only])
                else:
                    adapted.append([row[0], " — ".join(row[1:])])
            elif target_cols == 3 and len(row) == 4 and table_idx == 5:
                # 7 Timeline: [Phase, Duration, Dates, Activities] -> [Phase, Duration, Activities] (no specific dates)
                adapted.append([row[0], row[1], row[3]])
            else:
                head = row[: target_cols - 1]
                tail = " — ".join(row[target_cols - 1 :])
                adapted.append([*head, tail])
        else:
            adapted.append(row + [""] * (target_cols - len(row)))
    return adapted


def build_table_row_requests(
    tables: list[tuple[int, dict[str, Any]]], mapped_data: dict[int, list[list[str]]]
) -> list[dict[str, Any]]:
    """Build insertTableRow / deleteTableRow requests in reverse document order."""
    reqs: list[dict[str, Any]] = []
    for tbl_idx in range(len(tables) - 1, -1, -1):
        if tbl_idx not in mapped_data:
            continue
        _, el = tables[tbl_idx]
        tbl_start = el["startIndex"]
        cur_data_rows = len(el["table"]["tableRows"]) - 1
        want_rows = len(mapped_data[tbl_idx])
        if want_rows == 0:
            continue
        if want_rows > cur_data_rows:
            for _ in range(want_rows - cur_data_rows):
                reqs.append(
                    {
                        "insertTableRow": {
                            "tableCellLocation": {
                                "tableStartLocation": {"index": tbl_start},
                                "rowIndex": cur_data_rows,
                                "columnIndex": 0,
                            },
                            "insertBelow": True,
                        }
                    }
                )
        elif want_rows < cur_data_rows:
            for r_idx in range(cur_data_rows, want_rows, -1):
                reqs.append(
                    {
                        "deleteTableRow": {
                            "tableCellLocation": {
                                "tableStartLocation": {"index": tbl_start},
                                "rowIndex": r_idx,
                                "columnIndex": 0,
                            }
                        }
                    }
                )
    return reqs


def find_heading_index(body: list[dict[str, Any]], prefix: str) -> int | None:
    """Find body element index whose paragraph text starts with prefix."""
    for i, el in enumerate(body):
        if "paragraph" in el:
            txt = get_para_text(el).strip()
            if txt.lower().startswith(prefix.lower()):
                return i
    return None


def make_replace_para_edits(
    el: dict[str, Any], new_text: str, bold_prefix_before_colon: bool = False
) -> list[tuple[int, dict[str, Any]]]:
    """Create (sort_index, request) pairs to replace a paragraph's text while keeping its style."""
    si = el["startIndex"]
    ei = el["endIndex"]
    edits: list[tuple[int, dict[str, Any]]] = []
    # Delete existing content before trailing '\n'
    if ei - 1 > si:
        edits.append((si, {"deleteContentRange": {"range": {"startIndex": si, "endIndex": ei - 1}}}))
    if new_text:
        edits.append((si, {"insertText": {"location": {"index": si}, "text": new_text}}))
        if bold_prefix_before_colon and ":" in new_text:
            colon_pos = new_text.index(":") + 1
            edits.append(
                (
                    si,
                    {
                        "updateTextStyle": {
                            "range": {"startIndex": si, "endIndex": si + colon_pos},
                            "textStyle": {"bold": True},
                            "fields": "bold",
                        }
                    },
                )
            )
    return edits


def make_replace_section_edits(
    body: list[dict[str, Any]],
    start_body_idx: int,
    end_body_idx: int,
    new_lines: list[str],
    bold_prefix: bool = False,
) -> list[tuple[int, dict[str, Any]]]:
    """Replace non-empty content paragraphs in [start_body_idx, end_body_idx) with new_lines."""
    para_indices = [
        i
        for i in range(start_body_idx, end_body_idx)
        if "paragraph" in body[i]
        and (
            get_para_text(body[i]).strip()
            or body[i]["paragraph"].get("bullet") is not None
        )
    ]
    if not para_indices:
        return []
    if not new_lines:
        # Clear placeholder text safely without deleting paragraph newlines
        edits = []
        for b_idx in para_indices:
            el = body[b_idx]
            si, ei = el["startIndex"], el["endIndex"]
            if ei - 1 > si:
                edits.append((si, {"deleteContentRange": {"range": {"startIndex": si, "endIndex": ei - 1}}}))
        return edits

    edits: list[tuple[int, dict[str, Any]]] = []
    n_slots = len(para_indices)
    n_items = len(new_lines)

    for idx_pos, b_idx in enumerate(para_indices):
        el = body[b_idx]
        if idx_pos < n_items - 1 or (idx_pos == n_items - 1 and n_items <= n_slots):
            edits.extend(make_replace_para_edits(el, new_lines[idx_pos], bold_prefix))
        elif idx_pos == n_slots - 1 and n_items > n_slots:
            combined = "\n".join(new_lines[idx_pos:])
            edits.extend(make_replace_para_edits(el, combined, bold_prefix=False))
        else:
            # Extra template paragraph: delete whole paragraph only if next element is also a paragraph
            si, ei = el["startIndex"], el["endIndex"]
            next_is_para = (b_idx + 1 < len(body)) and ("paragraph" in body[b_idx + 1])
            del_end = ei if next_is_para else ei - 1
            if del_end > si:
                edits.append((si, {"deleteContentRange": {"range": {"startIndex": si, "endIndex": del_end}}}))
    return edits


def upload_temp_image_to_drive(image_path: Path) -> tuple[str, str]:
    """Upload a local PNG image to Drive and return (file_id, web_content_link)."""
    meta = {"name": f"_tmp_sow_arch_{image_path.name}"}
    res = subprocess.run(
        [
            "gws",
            "drive",
            "files",
            "create",
            "--json",
            json.dumps(meta),
            "--upload",
            str(image_path),
            "--params",
            '{"fields": "id,webContentLink"}',
        ],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Failed to upload image {image_path}: {res.stderr}")
    info = json.loads(res.stdout)
    file_id = info["id"]

    # Make temporarily readable so Google Docs API insertInlineImage can fetch it
    run_gws(
        [
            "drive",
            "permissions",
            "create",
            "--params",
            json.dumps({"fileId": file_id}),
        ],
        stdin_json={"role": "reader", "type": "anyone"},
    )
    return file_id, f"https://drive.google.com/uc?export=download&id={file_id}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Fill an English SOW Markdown into the official Google Doc template.")
    parser.add_argument("markdown_file", help="Path to the English SOW .md file")
    parser.add_argument("--template-id", default=DEFAULT_TEMPLATE_ID, help="Template Google Doc ID")
    parser.add_argument("--folder-id", default=None, help="Target Google Drive folder ID")
    parser.add_argument("--title", default=None, help="Title for the new Google Doc")
    args = parser.parse_args()

    md_path = Path(args.markdown_file).resolve()
    if not md_path.exists():
        sys.exit(f"Markdown file not found: {md_path}")

    sow = parse_sow_markdown(md_path)
    meta = sow["meta"]
    secs = sow["sections"]

    customer_name = meta.get("Customer Name", md_path.stem)
    project_name = meta.get("Project Name", md_path.stem)
    doc_title = args.title or f"PSF SOW - {customer_name.split('(')[0].strip()}"

    # 1. Copy template Google Doc
    copy_body: dict[str, Any] = {"name": doc_title}
    if args.folder_id:
        copy_body["parents"] = [args.folder_id]
    copied = run_gws(
        ["drive", "files", "copy", "--params", json.dumps({"fileId": args.template_id, "supportsAllDrives": True})],
        stdin_json=copy_body,
    )
    doc_id = copied["id"]
    print(f"Created Google Doc copy: {doc_id} (title: {doc_title})")

    # 2. Fetch copied doc & adjust table row counts (Pass 1)
    doc = run_gws(["docs", "documents", "get", "--params", json.dumps({"documentId": doc_id})])
    body = doc["body"]["content"]
    tables = find_tables(body)

    raw_tables: dict[int, list[list[str]]] = {}
    if secs["2.1"]["tables"]:
        raw_tables[0] = secs["2.1"]["tables"][0]
    if secs["2.2"]["tables"]:
        raw_tables[1] = secs["2.2"]["tables"][0]
    if secs["2.3"]["tables"]:
        raw_tables[2] = secs["2.3"]["tables"][0]
    if secs["4"]["tables"]:
        raw_tables[3] = secs["4"]["tables"][0]
    if secs["5.3"]["tables"]:
        raw_tables[4] = secs["5.3"]["tables"][0]
    if secs["7"]["tables"]:
        raw_tables[5] = secs["7"]["tables"][0]
    for tbl in secs["8"]["tables"]:
        hdr = " ".join(tbl[0]).lower()
        if "readiness" in hdr or "portal" in hdr:
            raw_tables[7] = tbl
        elif "customer" in hdr:
            raw_tables[8] = tbl
        else:
            raw_tables[6] = tbl
    if secs["9.1"]["tables"]:
        raw_tables[9] = secs["9.1"]["tables"][0]

    adapted_tables: dict[int, list[list[str]]] = {}
    for t_idx, md_tbl in raw_tables.items():
        if t_idx < len(tables):
            cols = tables[t_idx][1]["table"]["columns"]
            adapted_tables[t_idx] = adapt_table_rows(md_tbl, cols, t_idx)

    row_reqs = build_table_row_requests(tables, adapted_tables)
    if row_reqs:
        run_gws(
            ["docs", "documents", "batchUpdate", "--params", json.dumps({"documentId": doc_id})],
            stdin_json={"requests": row_reqs},
        )
        doc = run_gws(["docs", "documents", "get", "--params", json.dumps({"documentId": doc_id})])
        body = doc["body"]["content"]
        tables = find_tables(body)

    # 3. Collect all text, table cell, and image edits (Pass 2)
    all_edits: list[tuple[int, dict[str, Any]]] = []

    # 3a. Table cell replacements
    for t_idx, rows in adapted_tables.items():
        if t_idx >= len(tables):
            continue
        t_rows = tables[t_idx][1]["table"]["tableRows"]
        for r_offset, row_vals in enumerate(rows):
            r_idx = r_offset + 1
            if r_idx >= len(t_rows):
                break
            cells = t_rows[r_idx]["tableCells"]
            for c_idx, val in enumerate(row_vals):
                if c_idx >= len(cells):
                    break
                cell_paras = [c for c in cells[c_idx].get("content", []) if "paragraph" in c]
                if not cell_paras:
                    continue
                # Replace entire cell content while preserving the cell's final mandatory newline
                cell_si = cell_paras[0]["startIndex"]
                cell_ei = cell_paras[-1]["endIndex"]
                if cell_ei - 1 > cell_si:
                    all_edits.append((cell_si, {"deleteContentRange": {"range": {"startIndex": cell_si, "endIndex": cell_ei - 1}}}))
                if val:
                    all_edits.append((cell_si, {"insertText": {"location": {"index": cell_si}, "text": val}}))

    # 3b. Cover page fields
    # [1]: Partner, [2]: Customer, [4]: Project Title, [8]: Date, [9]: Lead
    date_val = meta.get("Date", "")
    raw_lead = meta.get("Lead", "Amy Lu")
    # Extract person name from formats like "Master Concept Delivery Team (Amy Lu, AI / Data Engineer)"
    lead_m = re.search(r"\(([^,)]+)", raw_lead)
    lead_val = lead_m.group(1).strip() if lead_m else raw_lead.split(",")[0].strip()
    if len(body) > 9:
        all_edits.extend(make_replace_para_edits(body[1], meta.get("Partner Name", "Master Concept International Ltd")))
        all_edits.extend(make_replace_para_edits(body[2], customer_name))
        all_edits.extend(make_replace_para_edits(body[4], project_name))
        all_edits.extend(make_replace_para_edits(body[8], date_val))
        all_edits.extend(make_replace_para_edits(body[9], lead_val))

    # 3c. Body sections by heading anchors
    idx_exec = find_heading_index(body, "Executive Summary")
    idx_proj_ov = find_heading_index(body, "Project Overview")
    idx_proj_obj = find_heading_index(body, "Project Objectives")
    idx_1_1 = find_heading_index(body, "1.1 Partner Overview")
    idx_1_2 = find_heading_index(body, "1.2 Customer Overview")
    idx_req = find_heading_index(body, "Requirements and Solution Overview")
    idx_2_1 = find_heading_index(body, "2.1 Functional Requirements")
    idx_2_2 = find_heading_index(body, "2.2 Non-Functional Requirements")
    idx_2_3 = find_heading_index(body, "2.3 Architecture Overview")
    idx_2_4 = find_heading_index(body, "2.4 Google Cloud Consumption Plan")
    idx_act = find_heading_index(body, "Activities")
    idx_3_1 = find_heading_index(body, "3.1 Phase 1")
    idx_3_2 = find_heading_index(body, "3.2 Phase 2")
    idx_3_3 = find_heading_index(body, "3.3 Phase 3")
    idx_3_4 = find_heading_index(body, "3.4 Phase 4")
    idx_deliv = find_heading_index(body, "Deliverables")
    idx_5_1 = find_heading_index(body, "5.1 Out of Scope")
    idx_5_2 = find_heading_index(body, "5.2 Assumptions")
    idx_5_3 = find_heading_index(body, "5.3 Risks")
    idx_6 = find_heading_index(body, "6. SOW Success Criteria")
    idx_7 = find_heading_index(body, "7. Estimated Timeline")
    idx_8 = find_heading_index(body, "8. Project Roles")
    idx_9_2 = find_heading_index(body, "9.2 Expenses")
    idx_10 = find_heading_index(body, "10. Acceptance")

    if idx_exec and idx_proj_ov:
        all_edits.extend(make_replace_section_edits(body, idx_exec + 1, idx_proj_ov, secs["executive_summary"]["paragraphs"]))
    if idx_proj_ov and idx_proj_obj:
        ov_lines = secs["project_overview"]["paragraphs"] + secs["project_overview"]["bullets"]
        all_edits.extend(make_replace_section_edits(body, idx_proj_ov + 1, idx_proj_obj, ov_lines, bold_prefix=True))
    if idx_proj_obj and idx_1_1:
        all_edits.extend(make_replace_section_edits(body, idx_proj_obj + 1, idx_1_1, secs["project_objectives"]["bullets"], bold_prefix=True))
    if idx_1_1 and idx_1_2:
        all_edits.extend(make_replace_section_edits(body, idx_1_1 + 1, idx_1_2, secs["1.1"]["paragraphs"]))
    if idx_1_2 and idx_req:
        c_lines = secs["1.2"]["paragraphs"] + secs["1.2"]["bullets"]
        all_edits.extend(make_replace_section_edits(body, idx_1_2 + 1, idx_req, c_lines))
    if idx_2_1:
        all_edits.extend(make_replace_section_edits(body, idx_2_1 + 1, tables[0][0], secs["2.1"]["paragraphs"]))
    if idx_2_2:
        all_edits.extend(make_replace_section_edits(body, idx_2_2 + 1, tables[1][0], secs["2.2"]["paragraphs"]))

    # 2.3 intro paragraph & optional architecture diagram
    temp_drive_file_id: str | None = None
    if idx_2_3:
        # Find the image paragraph between idx_2_3 and tables[2][0]
        img_para_idx = None
        for k in range(idx_2_3 + 1, tables[2][0]):
            if "paragraph" in body[k] and any("inlineObjectElement" in r for r in body[k]["paragraph"].get("elements", [])):
                img_para_idx = k
                break
        text_end = img_para_idx if img_para_idx else tables[2][0]
        all_edits.extend(make_replace_section_edits(body, idx_2_3 + 1, text_end, secs["2.3"]["paragraphs"]))

        img_rel = secs["2.3"]["image"]
        if img_rel and img_para_idx:
            img_abs = (md_path.parent / img_rel).resolve()
            if img_abs.exists():
                temp_drive_file_id, img_url = upload_temp_image_to_drive(img_abs)
                p_el = body[img_para_idx]
                for r in p_el["paragraph"]["elements"]:
                    if "inlineObjectElement" in r:
                        rsi, rei = r["startIndex"], r["endIndex"]
                        all_edits.append((rsi, {"deleteContentRange": {"range": {"startIndex": rsi, "endIndex": rei}}}))
                        all_edits.append(
                            (
                                rsi,
                                {
                                    "insertInlineImage": {
                                        "location": {"index": rsi},
                                        "uri": img_url,
                                        "objectSize": {"width": {"magnitude": 460, "unit": "PT"}},
                                    }
                                },
                            )
                        )
                        break

    if idx_2_4 and idx_act:
        c_plan = secs["2.4"]["paragraphs"] + secs["2.4"]["bullets"]
        all_edits.extend(make_replace_section_edits(body, idx_2_4 + 1, idx_act, c_plan))

    if idx_act and idx_3_1:
        all_edits.extend(make_replace_section_edits(body, idx_act + 1, idx_3_1, secs["3.1"]["paragraphs"] if not secs["3.1"]["bullets"] else ["This project is organized into the phases described below."]))
    if idx_3_1 and idx_3_2:
        all_edits.extend(make_replace_section_edits(body, idx_3_1 + 1, idx_3_2, secs["3.1"]["bullets"] or secs["3.1"]["paragraphs"], bold_prefix=True))
    if idx_3_2 and idx_3_3:
        all_edits.extend(make_replace_section_edits(body, idx_3_2 + 1, idx_3_3, secs["3.2"]["bullets"] or secs["3.2"]["paragraphs"], bold_prefix=True))
    if idx_3_3 and idx_3_4:
        all_edits.extend(make_replace_section_edits(body, idx_3_3 + 1, idx_3_4, secs["3.3"]["bullets"] or secs["3.3"]["paragraphs"], bold_prefix=True))
    if idx_3_4 and idx_deliv:
        all_edits.extend(make_replace_section_edits(body, idx_3_4 + 1, idx_deliv, secs["3.4"]["bullets"] or secs["3.4"]["paragraphs"], bold_prefix=True))
    if idx_deliv:
        all_edits.extend(make_replace_section_edits(body, idx_deliv + 1, tables[3][0], secs["4"]["paragraphs"]))
    if idx_5_1 and idx_5_2:
        oos = secs["5.1"]["paragraphs"] + secs["5.1"]["bullets"]
        all_edits.extend(make_replace_section_edits(body, idx_5_1 + 1, idx_5_2, oos))
    if idx_5_2 and idx_5_3:
        all_edits.extend(make_replace_section_edits(body, idx_5_2 + 1, idx_5_3, secs["5.2"]["bullets"] or secs["5.2"]["paragraphs"]))
    if idx_5_3:
        all_edits.extend(make_replace_section_edits(body, idx_5_3 + 1, tables[4][0], secs["5.3"]["paragraphs"]))
    if idx_6 and idx_7:
        crit = secs["6"]["paragraphs"] + secs["6"]["bullets"]
        all_edits.extend(make_replace_section_edits(body, idx_6 + 1, idx_7, crit, bold_prefix=True))
    if idx_7:
        tl_lines = secs["7"]["paragraphs"] + secs["7"]["bullets"]
        all_edits.extend(make_replace_section_edits(body, idx_7 + 1, tables[5][0], tl_lines))
    if idx_8:
        all_edits.extend(make_replace_section_edits(body, idx_8 + 1, tables[6][0], secs["8"]["paragraphs"]))
    if idx_9_2 and idx_10:
        all_edits.extend(make_replace_section_edits(body, idx_9_2 + 1, idx_10, secs["9.2"]["paragraphs"]))

    # 3d. Section 10 Acceptance (Customer name/title)
    if idx_10:
        acc_lines = secs["10"]["paragraphs"]
        cust_name_line = next((l for l in acc_lines if l.startswith("Name:")), None)
        cust_title_line = next((l for l in acc_lines if l.startswith("Title:")), None)
        for k in range(idx_10 + 1, len(body)):
            if "paragraph" not in body[k]:
                continue
            txt = get_para_text(body[k]).strip()
            if "FreeSpirit" in txt or "契合点" in txt:
                all_edits.extend(make_replace_para_edits(body[k], customer_name))
            elif txt.startswith("Name:") and "Jason" not in txt and cust_name_line:
                all_edits.extend(make_replace_para_edits(body[k], cust_name_line))
                cust_name_line = None
            elif txt.startswith("Title:") and "General" not in txt and cust_title_line:
                all_edits.extend(make_replace_para_edits(body[k], cust_title_line))
                cust_title_line = None

    # Sort edits in descending startIndex order (preserving relative order for same index)
    # Note: for same startIndex, deleteContentRange must run BEFORE insertText, which must run BEFORE updateTextStyle.
    def sort_key(item: tuple[int, dict[str, Any]]) -> tuple[int, int]:
        idx, req = item
        if "deleteContentRange" in req:
            prio = 2
        elif "insertText" in req or "insertInlineImage" in req:
            prio = 1
        else:
            prio = 0
        return (idx, prio)

    all_edits.sort(key=sort_key, reverse=True)
    batch_requests = [req for _, req in all_edits]

    if batch_requests:
        run_gws(
            ["docs", "documents", "batchUpdate", "--params", json.dumps({"documentId": doc_id})],
            stdin_json={"requests": batch_requests},
        )

    # Clean up temporary Drive image if uploaded
    if temp_drive_file_id:
        subprocess.run(
            ["gws", "drive", "files", "delete", "--params", json.dumps({"fileId": temp_drive_file_id})],
            capture_output=True,
        )

    print(f"SUCCESS: https://docs.google.com/document/d/{doc_id}/edit")


if __name__ == "__main__":
    main()
