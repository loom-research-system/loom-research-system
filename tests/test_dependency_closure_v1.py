from loom_validator.dependency_closure_v1 import derive_transitive_dependency_closure

def graph():
    return [
        {"id":"CLM-CASE-001","type":"claim","case_id":"CASE","evidence_ids":["EVD-CASE-001"]},
        {"id":"EVD-CASE-001","type":"evidence","case_id":"CASE","source_id":"SRC-CASE-001","source_version":1,"preservation_artifact_id":"CAP-CASE-001"},
        {"id":"SRC-CASE-001","type":"source","case_id":"CASE","record_version":1,"preservation":{"artifacts":[{"artifact_id":"CAP-CASE-001","sha256":"sha256:"+"a"*64}]}},
        {"id":"OBS-CASE-001","type":"observation","case_id":"CASE","evidence_ids":["EVD-CASE-001"]},
        {"id":"VER-CASE-001","type":"verification","case_id":"CASE","claim_id":"CLM-CASE-001","evidence_ids":["EVD-CASE-001"]},
        {"id":"EVT-CASE-001","type":"event","case_id":"CASE","sequence":1},
    ]

def inventory():
    ids=["CLM-CASE-001","EVD-CASE-001","SRC-CASE-001","OBS-CASE-001","VER-CASE-001","EVT-CASE-001"]
    return {"case_id":"CASE","records":[{"record_id":x} for x in sorted(ids)]}

def manifest():
    return {"case_scope_inventory":{"case_id":"CASE"},"claims":["CLM-CASE-001"],"evidence":["EVD-CASE-001"],
            "sources":["SRC-CASE-001"],"observations":["OBS-CASE-001"],"events":["EVT-CASE-001"]}

def integrity():
    return {"preservation_artifact_hashes":[{"artifact_id":"CAP-CASE-001","source_id":"SRC-CASE-001",
            "preservation_level":"P1","hash_state":"original_hash_verified","artifact_sha256":"sha256:"+"a"*64}]}

def run(records=None, man=None, inv=None, rel=None):
    return derive_transitive_dependency_closure(records or graph(),man or manifest(),inv or inventory(),rel or integrity())

def test_complete_closure_passes():
    closure,errors=run()
    assert errors == []
    assert closure["verification"] == {"VER-CASE-001"}
    assert closure["source"] == {"SRC-CASE-001"}

def test_missing_source_manifest_member_rejected():
    m=manifest();m["sources"]=[]
    _,errors=run(man=m)
    assert any("missing derived dependencies" in e for e in errors)

def test_extra_manifest_evidence_rejected():
    g=graph()+[{"id":"EVD-CASE-002","type":"evidence","case_id":"CASE"}]
    inv=inventory();inv["records"].append({"record_id":"EVD-CASE-002"});inv["records"].sort(key=lambda x:x["record_id"])
    m=manifest();m["evidence"].append("EVD-CASE-002")
    _,errors=run(records=g,man=m,inv=inv)
    assert any("non-closure records" in e for e in errors)

def test_stale_source_version_rejected():
    g=graph();g[1]["source_version"]=2
    _,errors=run(records=g)
    assert any("stale Evidence" in e for e in errors)

def test_missing_s9_preservation_binding_rejected():
    _,errors=run(rel={"preservation_artifact_hashes":[]})
    assert any("omits required Source preservation artifacts" in e for e in errors)

def test_wrong_source_binding_rejected():
    rel=integrity();rel["preservation_artifact_hashes"][0]["source_id"]="SRC-CASE-999"
    _,errors=run(rel=rel)
    assert any("bound to wrong Source" in e for e in errors)

def test_cross_case_evidence_rejected():
    g=graph();g[1]["case_id"]="OTHER"
    _,errors=run(records=g)
    assert any("crosses case boundary" in e for e in errors)

def test_dangling_claim_evidence_rejected():
    g=graph();g[0]["evidence_ids"]=["EVD-CASE-404"]
    _,errors=run(records=g)
    assert any("dangling evidence_ids" in e for e in errors)

def test_wrongly_typed_claim_dependency_rejected():
    g=graph();g[0]["evidence_ids"]=["SRC-CASE-001"]
    _,errors=run(records=g)
    assert any("expected 'evidence'" in e for e in errors)

def test_substituted_preservation_digest_rejected():
    rel=integrity();rel["preservation_artifact_hashes"][0]["artifact_sha256"]="sha256:"+"b"*64
    _,errors=run(rel=rel)
    assert any("digest differs" in e for e in errors)

def test_extra_s9_artifact_rejected():
    rel=integrity();rel["preservation_artifact_hashes"].append({"artifact_id":"CAP-EXTRA-001","source_id":"SRC-CASE-001",
        "preservation_level":"P2","hash_state":"capture_hash_verified","artifact_sha256":"sha256:"+"b"*64})
    _,errors=run(rel=rel)
    assert any("outside required Source closure" in e for e in errors)

def test_inventory_missing_record_rejected():
    inv=inventory();inv["records"]=inv["records"][:-1]
    _,errors=run(inv=inv)
    assert any("complete case snapshot" in e for e in errors)

def test_verification_for_nonrendered_claim_excluded():
    g=graph()+[{"id":"CLM-CASE-002","type":"claim","case_id":"CASE","evidence_ids":[]},
       {"id":"VER-CASE-002","type":"verification","case_id":"CASE","claim_id":"CLM-CASE-002","evidence_ids":[]}]
    inv=inventory();inv["records"] += [{"record_id":"CLM-CASE-002"},{"record_id":"VER-CASE-002"}];inv["records"].sort(key=lambda x:x["record_id"])
    closure,errors=run(records=g,inv=inv)
    assert closure["verification"] == {"VER-CASE-001"}
    assert errors == []
