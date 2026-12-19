import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Student Insights | Learning Analytics",page_icon="🎓",layout="wide")
st.markdown("""
<style>
.stApp{background:#0b1220;color:#e5e7eb}
[data-testid="stSidebar"]{background:#111c30}
.block-container{padding-top:2rem}
h1,h2,h3{color:#f8fafc}
[data-testid="stMetric"]{background:#142238;border:1px solid #263a56;padding:16px;border-radius:14px}
div[data-testid="stMetricValue"]{color:#60a5fa}
</style>""",unsafe_allow_html=True)
BASE=Path(__file__).parent
df=pd.read_csv(BASE/"data"/"student_performance.csv")
st.title("🎓 Student Insights")
st.caption("Learning performance explorer | Python • Pandas • Plotly • Streamlit | Synthetic educational dataset")
with st.sidebar:
    st.header("Explore students")
    attendance=st.slider("Minimum attendance (%)",0,100,0)
    study=st.slider("Study hours per day",0.0,float(df.study_hours_per_day.max()),(0.0,float(df.study_hours_per_day.max())),step=.5)
    result=st.multiselect("Result",sorted(df.result.unique()),default=sorted(df.result.unique()))
    st.caption("Filters apply across all metrics and charts.")
view=df[(df.attendance_percent>=attendance)&
        df.study_hours_per_day.between(study[0],study[1])&df.result.isin(result)].copy()
if view.empty:
    st.warning("No students match these filters. Adjust the filters.")
    st.stop()
avg=view.final_score.mean()
pass_rate=view.result.eq("Pass").mean()*100
k1,k2,k3,k4=st.columns(4)
k1.metric("Students analysed",f"{len(view)}")
k2.metric("Average final score",f"{avg:.1f}/100")
k3.metric("Pass rate",f"{pass_rate:.1f}%")
k4.metric("Average attendance",f"{view.attendance_percent.mean():.1f}%")
st.divider()
left,right=st.columns(2)
with left:
    st.subheader("Study time and final score")
    fig=px.scatter(view,x="study_hours_per_day",y="final_score",color="result",
                   size="attendance_percent",hover_data=["student_id","previous_score"],
                   trendline="ols",template="plotly_dark",
                   color_discrete_sequence=["#60a5fa","#f59e0b"])
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                      xaxis_title="Study hours per day",yaxis_title="Final score")
    st.plotly_chart(fig,use_container_width=True)
with right:
    st.subheader("Attendance and final score")
    fig=px.scatter(view,x="attendance_percent",y="final_score",color="result",
                   hover_data=["student_id","study_hours_per_day"],template="plotly_dark")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig,use_container_width=True)
left,right=st.columns(2)
with left:
    st.subheader("Score distribution")
    fig=px.histogram(view,x="final_score",color="result",nbins=15,barmode="overlay",
                     opacity=.8,template="plotly_dark")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig,use_container_width=True)
with right:
    st.subheader("Average score by study group")
    bins=[-0.1,2,4,6,10]
    labels=["0–2 hrs","2–4 hrs","4–6 hrs","6+ hrs"]
    view["study_group"]=pd.cut(view.study_hours_per_day,bins=bins,labels=labels)
    grouped=view.groupby("study_group",observed=False).final_score.mean().reset_index()
    fig=px.bar(grouped,x="study_group",y="final_score",text_auto=".1f",template="plotly_dark",
               color="final_score",color_continuous_scale="Blues")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",coloraxis_showscale=False,
                      yaxis_title="Average final score",xaxis_title="")
    st.plotly_chart(fig,use_container_width=True)
st.subheader("Student support review")
at_risk=view[(view.final_score<50)|(view.attendance_percent<60)].sort_values("final_score")
if at_risk.empty:
    st.success("No students meet the simple review flags in the current filtered data.")
else:
    st.warning(f"{len(at_risk)} student(s) meet at least one review flag: score below 50 or attendance below 60%. This is a screening aid, not a diagnosis.")
    st.dataframe(at_risk[["student_id","attendance_percent","study_hours_per_day","previous_score","final_score","result"]],
                 use_container_width=True,hide_index=True)
st.subheader("Student records")
st.dataframe(view.sort_values("final_score",ascending=False),use_container_width=True,hide_index=True)
st.download_button("⬇ Download filtered student data",view.to_csv(index=False).encode(),
                   "student_performance_filtered.csv","text/csv")
st.info("Interpretation caution: correlations and patterns do not prove that one factor causes a change in scores. This synthetic dataset does not represent real students.")
