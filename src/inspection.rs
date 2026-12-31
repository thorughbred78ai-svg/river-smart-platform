// Inspection defect grading + repair prioritisation from caller-supplied
// findings. Original implementation; concept only from international MIT
// examples. Non-MIT projects (AGPL sewer CCTV AI, licence-unclear defect
// datasets) excluded: no code/data copied. Human sign-off required.
use axum::{http::StatusCode, response::{IntoResponse, Json}};
use serde_json::{json, Value};
fn grade(s: f64) -> &'static str { if s>=80.0 {"critical"} else if s>=60.0 {"major"} else if s>=40.0 {"moderate"} else if s>=20.0 {"minor"} else {"monitor"} }
fn action(g: &str) -> &'static str { match g {"critical"=>"immediate_repair_candidate","major"=>"scheduled_repair_candidate","moderate"=>"plan_repair_or_reinspect","minor"=>"monitor_next_cycle",_=>"routine_monitoring"} }
pub fn compute(i: &Value) -> Result<Value, String> {
  let findings = i["findings"].as_array().filter(|a| !a.is_empty())
    .ok_or("cannot_judge: need at least one finding")?;
  let approved = i["human_approved"].as_bool().unwrap_or(false);
  let mut items = vec![];
  for f in findings {
    let id = f["id"].as_str().unwrap_or("unknown");
    let (Some(sev), Some(code)) = (f["severity"].as_f64(), f["defect_code"].as_str()) else {
      items.push(json!({"id":id,"status":"cannot_judge","note":"missing severity or defect_code; not proof asset is sound"})); continue };
    if !(1.0..=5.0).contains(&sev) { items.push(json!({"id":id,"status":"cannot_judge","note":"severity must be 1-5"})); continue }
    let mut num = sev/5.0*60.0; let mut den = 60.0; let mut missing = vec![];
    match f["extent_pct"].as_f64() { Some(e) if (0.0..=100.0).contains(&e) => { num+=e/100.0*20.0; den+=20.0; } _ => missing.push("extent_pct") }
    match f["criticality"].as_f64() { Some(c) if (0.0..=10.0).contains(&c) => { num+=c/10.0*10.0; den+=10.0; } _ => missing.push("criticality") }
    match f["age_years"].as_f64() { Some(a) if a>=0.0 => { num+=(a/50.0).min(1.0)*10.0; den+=10.0; } _ => missing.push("age_years") }
    let score = num/den*100.0; let g = grade(score);
    items.push(json!({"id":id,"asset_type":f["asset_type"],"defect_code":code,"distance_m":f["distance_m"],
      "priority_score":(score*10.0).round()/10.0,"grade":g,"recommended_action":action(g),"missing_inputs":missing,
      "work_order_status": if approved {"approved_by_human"} else {"pending_human_approval"}}));
  }
  items.sort_by(|a,b| b["priority_score"].as_f64().unwrap_or(-1.0).partial_cmp(&a["priority_score"].as_f64().unwrap_or(-1.0)).unwrap());
  Ok(json!({"method":"transparent weighted defect grading (severity/extent/criticality/age), renormalised over known inputs",
    "findings":items,"evidence":"caller_supplied","image_analysis":false,
    "note_zh":"僅供巡檢修繕排序，缺陷判定與工單須人工簽核；cannot_judge 不代表設施完好",
    "note_en":"Repair prioritisation aid only; defect calls and work orders need human sign-off; cannot_judge is not proof an asset is sound"}))
}
pub async fn api_assess(Json(i): Json<Value>) -> impl IntoResponse {
  match compute(&i) { Ok(v)=>Json(v).into_response(),
    Err(e)=>(StatusCode::UNPROCESSABLE_ENTITY, Json(json!({"status":"cannot_judge","error":e}))).into_response() } }
#[cfg(test)] mod tests { use super::*;
  #[test] fn grades(){ let o=compute(&json!({"findings":[{"id":"a","defect_code":"scour","severity":5,"extent_pct":50,"criticality":8,"age_years":30},{"id":"b"}]})).unwrap();
    assert_eq!(o["findings"][0]["grade"],"critical"); assert_eq!(o["findings"][1]["status"],"cannot_judge"); }
  #[test] fn empty_err(){ assert!(compute(&json!({"findings":[]})).is_err()); } }
