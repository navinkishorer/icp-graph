from pathlib import Path

from icpgraph.detect import FileType, classify_customer_file, classify_file, detect


def test_classify_customer_csv_as_crm_export(tmp_path):
    path = tmp_path / "companies.csv"
    path.write_text("company,industry,deal_stage,pain,role\nAcme,SaaS,won,Scaling,CTO\n")
    assert classify_customer_file(path) == FileType.CRM_EXPORT
    assert classify_file(path) == FileType.CRM_EXPORT


def test_classify_customer_txt_as_transcript(tmp_path):
    path = tmp_path / "call.txt"
    path.write_text("Customer: Our legacy system cannot scale.\nRep: What else?\nCustomer said integrations are brittle.\n")
    assert classify_customer_file(path) == FileType.TRANSCRIPT
    assert classify_file(path) == FileType.TRANSCRIPT


def test_classify_customer_json_as_survey(tmp_path):
    path = tmp_path / "survey.json"
    path.write_text('[{"response":"Great product","nps":9,"satisfaction":"high"}]')
    assert classify_customer_file(path) == FileType.SURVEY
    assert classify_file(path) == FileType.SURVEY


def test_detect_includes_icp_file_buckets(tmp_path):
    (tmp_path / "accounts.csv").write_text("company,industry,won,pain\nAcme,AI,won,Scaling\n")
    (tmp_path / "interview.txt").write_text("Prospect: We need better reporting.\nCustomer said current tooling is slow.\n")
    result = detect(tmp_path)
    assert "crm_export" in result["files"]
    assert "transcript" in result["files"]
    assert len(result["files"]["crm_export"]) == 1
    assert len(result["files"]["transcript"]) == 1


# Phase 1: Firmographics normalization tests

def test_normalize_company_size_direct_keywords():
    from icpgraph.detect import normalize_company_size
    assert normalize_company_size("startup") == "Startup"
    assert normalize_company_size("Enterprise") == "Enterprise"
    assert normalize_company_size("SMB") == "SMB"
    assert normalize_company_size("mid-market") == "Mid-Market"


def test_normalize_company_size_employee_count():
    from icpgraph.detect import normalize_company_size
    assert normalize_company_size("25 employees") == "Startup"
    assert normalize_company_size("150 employees") == "SMB"
    assert normalize_company_size("2000 employees") == "Mid-Market"
    assert normalize_company_size("10000 employees") == "Enterprise"


def test_normalize_revenue_range_raw_numbers():
    from icpgraph.detect import normalize_revenue_range
    assert normalize_revenue_range("$5000000") == "$1M-10M"
    assert normalize_revenue_range("$50000000") == "$50M-100M"
    assert normalize_revenue_range("$150000000") == "$100M+"


def test_normalize_revenue_range_shorthand():
    from icpgraph.detect import normalize_revenue_range
    assert normalize_revenue_range("5M") == "$1M-10M"
    assert normalize_revenue_range("$50M") == "$50M-100M"
    assert normalize_revenue_range("$500M") == "$100M+"


def test_infer_geographic_region_emea():
    from icpgraph.detect import infer_geographic_region
    assert infer_geographic_region("London, UK") == "EMEA"
    assert infer_geographic_region("France") == "EMEA"
    assert infer_geographic_region("Germany") == "EMEA"


def test_infer_geographic_region_apac():
    from icpgraph.detect import infer_geographic_region
    assert infer_geographic_region("Tokyo, Japan") == "APAC"
    assert infer_geographic_region("Singapore") == "APAC"
    assert infer_geographic_region("Hong Kong") == "APAC"


def test_infer_geographic_region_north_america():
    from icpgraph.detect import infer_geographic_region
    assert infer_geographic_region("San Francisco, USA") == "North America"
    assert infer_geographic_region("Canada") == "North America"
    assert infer_geographic_region("New York") == "North America"


def test_infer_geographic_region_latam():
    from icpgraph.detect import infer_geographic_region
    assert infer_geographic_region("São Paulo, Brazil") == "LATAM"
    assert infer_geographic_region("Mexico") == "LATAM"
    assert infer_geographic_region("Argentina") == "LATAM"
