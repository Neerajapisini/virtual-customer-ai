import streamlit as st
import pandas as pd
import plotly.express as px
from persona_engine import run_research
from database import (init_db, save_experiment, get_experiments, get_experiment_data,
                      create_account, verify_account, save_research_note, get_research_notes)
from reporting import create_pdf

st.set_page_config(page_title="Virtual Customer AI", page_icon="🧠", layout="wide", initial_sidebar_state="expanded")
init_db()

# ---------- Login / account access ----------
if "authenticated_user" not in st.session_state:
    st.session_state["authenticated_user"] = None

if not st.session_state["authenticated_user"]:
    st.markdown("""
    <style>
    .stApp {background:linear-gradient(135deg,#f7f6fb,#eeebf8);}
    [data-testid="stAppViewContainer"] .main .block-container {max-width:540px;padding-top:7vh;}
    .login-card {background:white;border:1px solid #eeeaf5;border-radius:22px;padding:30px 34px;box-shadow:0 12px 35px #30245f12;}
    </style>
    <div class="login-card"><h1 style="color:#30245f;margin-bottom:4px">✦ Virtual Customer AI</h1>
    <p style="color:#817b91">Sign in to your product research workspace</p></div>
    """, unsafe_allow_html=True)
    login_tab, register_tab = st.tabs(["Login", "Create account"])
    with login_tab:
        with st.form("login_form"):
            uid = st.text_input("User ID")
            pwd = st.text_input("Password", type="password")
            ok = st.form_submit_button("Login", use_container_width=True)
        if ok:
            if verify_account(uid, pwd):
                st.session_state["authenticated_user"] = uid.strip().lower()
                st.rerun()
            else:
                st.error("Incorrect user ID or password.")
        st.caption("Your account is stored in the local project database.")
    with register_tab:
        with st.form("register_form"):
            new_uid = st.text_input("Choose a user ID")
            new_pwd = st.text_input("Create password (minimum 8 characters)", type="password")
            confirm_pwd = st.text_input("Confirm password", type="password")
            create = st.form_submit_button("Create account", use_container_width=True)
        if create:
            if new_pwd != confirm_pwd:
                st.error("Passwords do not match.")
            else:
                success, message = create_account(new_uid, new_pwd)
                (st.success if success else st.error)(message)
    st.info("Forgot your password? This local prototype does not store recovery details. Contact your project administrator or reset the local account database.")
    st.stop()

# ---------- Visual system ----------
st.markdown("""
<style>
:root { --ink:#211b38; --muted:#77748a; --purple:#6741d9; --purple2:#8b6cf0; --line:#eeeaf6; }
.stApp {background:#f7f6fb;}
[data-testid="stAppViewContainer"] .main .block-container {
  max-width:100%; width:100%; padding:1.35rem 2.35rem 3rem 2.35rem;
}
[data-testid="stHeader"] {background:rgba(247,246,251,.92);}
section[data-testid="stSidebar"] {background:#24183f; min-width:255px; max-width:255px;}
section[data-testid="stSidebar"] > div {padding:1.2rem .85rem;}
section[data-testid="stSidebar"] * {color:#f5f0ff;}
section[data-testid="stSidebar"] [data-testid="stRadio"] label {
  padding: .48rem .65rem; border-radius:10px; font-size:14px;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {background:#3a2a5c;}
section[data-testid="stSidebar"] [data-testid="stRadio"] label[data-checked="true"] {background:#503779;}
.brand {font-size:21px;font-weight:800;letter-spacing:-.5px;color:white;padding:4px 8px 18px;}
.brand small {display:block;color:#c8bce0;font-size:11px;font-weight:500;letter-spacing:1.2px;margin-top:4px;}
.side-label {color:#aa9bc8;font-size:10px;font-weight:800;letter-spacing:1.4px;padding:14px 9px 5px;}
.topline {display:flex;justify-content:space-between;align-items:center;margin-bottom:18px;color:#77748a;font-size:13px;}
.hero {background:linear-gradient(110deg,#261944 0%,#50338c 58%,#7657d7 100%);padding:30px 34px;border-radius:20px;color:white;margin:4px 0 24px;width:100%;box-shadow:0 12px 30px rgba(55,35,93,.12);}
.hero h1 {color:white;font-size:31px;letter-spacing:-.8px;margin:0;font-weight:800;}
.hero p {color:#e5dcf7;margin:8px 0 0;font-size:14px;}
.eyebrow {font-size:10px;letter-spacing:1.6px;text-transform:uppercase;color:#cfc0f4;font-weight:800;margin-bottom:8px;}
.section-title {font-size:18px;font-weight:800;color:#29233d;margin:18px 0 12px;}
.panel {background:white;border:1px solid #eeeaf5;border-radius:16px;padding:18px 20px;box-shadow:0 3px 14px rgba(36,24,63,.035);height:100%;}
.panel-kicker {color:#817b91;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;}
.panel-value {color:#251d3b;font-size:27px;font-weight:800;margin-top:7px;}
.panel-note {color:#8b8798;font-size:12px;margin-top:3px;}
div[data-testid="stMetric"] {background:white;border:1px solid #eeeaf5;padding:15px 17px;border-radius:14px;box-shadow:0 3px 14px rgba(36,24,63,.03);}
div[data-testid="stMetricLabel"] p {font-size:12px;color:#77748a;}
div[data-testid="stMetricValue"] {font-size:27px;color:#29213e;}
.stButton>button, .stDownloadButton>button, div[data-testid="stFormSubmitButton"] button {border-radius:10px;border:0;background:#6741d9;color:white;font-weight:700;padding:.62rem 1rem;}
.stButton>button:hover, .stDownloadButton>button:hover {background:#5030b5;color:white;}
div[data-testid="stTabs"] button {font-weight:700;}
div[data-testid="stDataFrame"] {border-radius:12px;overflow:hidden;}
hr {border-color:#eeeaf5;}
.note {background:#f0ecfb;border-left:4px solid #7955dc;padding:12px 15px;border-radius:9px;color:#51456e;font-size:13px;}
@media(max-width:850px){[data-testid="stAppViewContainer"] .main .block-container{padding:1rem;}section[data-testid="stSidebar"]{min-width:220px;max-width:220px;}}
</style>
""", unsafe_allow_html=True)

PAGES = {
    "🏠  Overview": "Overview",
    "＋  New Research": "New Research",
    "👥  Virtual Customers": "Virtual Customers",
    "💬  Customer Insights": "Customer Insights",
    "🧭  User Journeys": "User Journeys",
    "📊  Analytics": "Analytics",
    "📁  Research History": "Research History",
    "📄  Reports": "Reports",
}
st.sidebar.markdown('<div class="brand">✦ Virtual Customer AI<small>PRODUCT RESEARCH STUDIO</small></div>', unsafe_allow_html=True)
st.sidebar.markdown('<div class="side-label">WORKSPACE</div>', unsafe_allow_html=True)
if st.session_state.get("nav_target"):
    target=st.session_state.pop("nav_target")
    for label,name in PAGES.items():
        if name==target:
            st.session_state["nav_radio"]=label
            break
page_label = st.sidebar.radio("Navigate", list(PAGES.keys()), label_visibility="collapsed", key="nav_radio")
page = PAGES[page_label]
st.sidebar.markdown("---")
st.sidebar.caption(f"Signed in as: {st.session_state['authenticated_user']}")
if st.sidebar.button("Log out", use_container_width=True):
    st.session_state["authenticated_user"] = None
    st.rerun()
st.sidebar.markdown('<div class="side-label">ABOUT THIS PROJECT</div>', unsafe_allow_html=True)
st.sidebar.caption("Simulate product feedback. Explore patterns. Prepare research reports.")
st.sidebar.markdown('<div style="padding:12px 9px;color:#c9bddf;font-size:11px;">● Simulation environment<br/>Version 3.0</div>', unsafe_allow_html=True)

def hero(kicker, title, subtitle):
    st.markdown(f'<div class="hero"><div class="eyebrow">{kicker}</div><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)

def latest_data():
    return st.session_state.get("research")

def need_data():
    data = latest_data()
    if not data:
        st.info("No active research yet. Open **New Research** to create your first simulation.")
        return None
    return data

def chart_layout(fig, height=330):
    fig.update_layout(height=height, margin=dict(l=12,r=12,t=55,b=12), paper_bgcolor="white",
                      plot_bgcolor="white", font=dict(family="Arial",color="#514b63"),
                      title_font=dict(size=15,color="#29233d"), legend_title_text="")
    return fig

# ---------- Overview ----------
if page == "Overview":
    hero("RESEARCH WORKSPACE", "Understand your future customers", "A virtual research studio to explore product ideas, customer preferences and user journeys.")
    experiments = get_experiments()
    data = latest_data()
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("📁 Saved studies",len(experiments))
    c2.metric("👥 Virtual customers",len(data["personas"]) if data else "—")
    c3.metric("⭐ Features tested",len(data["features"]) if data else "—")
    c4.metric("🧪 Workspace", "Active" if data else "Ready")
    st.markdown('<div class="section-title">Start your research</div>',unsafe_allow_html=True)
    cards = st.columns(3)
    for col,icon,title,desc,target in [
        (cards[0],"＋","Create new research","Set up a product study and generate synthetic customers.","New Research"),
        (cards[1],"👥","Explore virtual customers","Review profiles, budgets, interests and behaviour.","Virtual Customers"),
        (cards[2],"📊","Understand the results","Compare feature ratings and customer segments.","Analytics")]:
        with col:
            st.markdown(f'<div class="panel"><div style="font-size:27px">{icon}</div><h3 style="margin:10px 0 5px;color:#29233d">{title}</h3><div style="color:#817b91;font-size:13px;min-height:42px">{desc}</div></div>',unsafe_allow_html=True)
            if st.button(f"Open {title} →",key=f"go_{target}",use_container_width=True):
                st.session_state["nav_target"]=target
                st.rerun()
    st.markdown('<div class="section-title">Your research workflow</div>',unsafe_allow_html=True)
    steps=st.columns(4)
    for col,icon,title,desc in zip(steps,["📝","👥","💬","📈"],["Define","Simulate","Explore","Analyse"],["Describe your product and features.","Generate virtual customer profiles.","Review interviews and user journeys.","Understand ratings and export reports."]):
        with col:
            st.markdown(f'<div class="panel"><div style="font-size:24px">{icon}</div><b style="color:#302846">{title}</b><p style="font-size:12px;color:#817b91">{desc}</p></div>',unsafe_allow_html=True)
    st.markdown('<div class="section-title">All project features</div>',unsafe_allow_html=True)
    feature_items = [
        ("👤 Persona generation", "Creates virtual customers with name, age, occupation, interests and budget."),
        ("🧠 Behaviour & psychology", "Assigns simulated behaviour patterns, price sensitivity, brand loyalty and technology adoption."),
        ("💬 Interview simulation", "Generates answers to your selected product research question."),
        ("⭐ Feature feedback", "Creates ratings for each product feature and highlights customer preferences."),
        ("🧭 User journey mapping", "Shows the possible steps customers may follow while using the product."),
        ("📊 Analytics dashboard", "Displays rating summaries, feature comparisons and customer segment charts."),
        ("🔎 Customer directory", "Searches and exports generated virtual customer profiles."),
        ("🗂️ Research history", "Saves studies in the local SQLite database for later review."),
        ("📝 Research observations", "Lets researchers save notes and action items with a study."),
        ("📄 Reports & exports", "Downloads a PDF report and CSV files for feedback, interviews and journeys."),
        ("🔐 Login system", "Provides local account creation, login and logout for the workspace.")
    ]
    feature_cols = st.columns(3)
    for i, (name, desc) in enumerate(feature_items):
        with feature_cols[i % 3]:
            st.markdown(f'<div class="panel" style="margin-bottom:12px;min-height:125px"><b style="color:#302846">{name}</b><p style="font-size:12px;color:#817b91;margin:8px 0 0">{desc}</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="note">ⓘ This is a rule-based synthetic research prototype. Generated responses are simulated and are not real customer opinions or proof of market demand.</div>',unsafe_allow_html=True)

# ---------- New research ----------
if page == "New Research":
    hero("STUDY SETUP", "Create a new research study", "Define what you want to test. The system will generate virtual customer profiles and simulated feedback.")
    with st.form("research_form"):
        left,right=st.columns([1.15,.85],gap="large")
        with left:
            st.markdown("#### ① Product details")
            product=st.text_input("Product / service name", "Online Shopping App")
            description=st.text_area("What does your product do?", "An online shopping application with product search, reviews, discounts and delivery options.",height=110)
            question=st.text_input("Main interview question","What do you expect from this product?")
        with right:
            st.markdown("#### ② Simulation settings")
            n=st.slider("Number of virtual customers",10,500,100,10)
            st.caption("More profiles create a larger simulated sample.")
            features_text=st.text_area("Product features — one per line","Free delivery\nCash on delivery\nAI recommendations\nDiscount offers\nEasy checkout\nProduct reviews",height=190)
        submitted=st.form_submit_button("🚀 Generate virtual customer research",use_container_width=True)
    if submitted:
        features=[x.strip() for x in features_text.splitlines() if x.strip()]
        if not product.strip() or not features:
            st.error("Please enter a product name and at least one feature.")
        else:
            with st.spinner("Creating personas, interviews, feedback and journeys..."):
                personas,interviews,feedback,journeys=run_research(product,features,n,question)
                df=pd.DataFrame(feedback)
                averages=df.groupby("feature")["rating"].mean()
                best=averages.idxmax()
                result=f"Highest-rated feature: {best} ({averages.max():.2f}/5)"
                eid=save_experiment(product,description,n,personas,interviews,feedback,journeys,result)
                st.session_state["research"]={"id":eid,"product":product,"description":description,"personas":personas,"interviews":interviews,"feedback":feedback,"journeys":journeys,"features":features,"result":result}
            st.success(f"Study completed and saved · Research ID #{eid}")
            a,b,c=st.columns(3)
            a.metric("Virtual customers",len(personas))
            b.metric("Features tested",len(features))
            c.metric("Top-rated feature",best,f'{averages.max():.2f} / 5')
            st.info("Open Customer Insights, Analytics or User Journeys from the left navigation to explore this study.")

# ---------- Virtual customers ----------
elif page == "Virtual Customers":
    hero("CUSTOMER DIRECTORY","Meet your virtual customers","Explore each generated profile and understand the simulated customer mix.")
    data=need_data()
    if data:
        df=pd.DataFrame(data["personas"])
        a,b,c,d=st.columns(4)
        a.metric("👥 Total profiles",len(df))
        b.metric("🎂 Average age",f'{df["age"].mean():.1f}' if "age" in df else "—")
        c.metric("💳 Most common budget",str(df["budget"].mode()[0]).title() if "budget" in df else "—")
        d.metric("🧩 Interests",df["interests"].nunique() if "interests" in df else "—")
        f1,f2=st.columns(2)
        with f1:
            st.plotly_chart(chart_layout(px.histogram(df,x="age",nbins=12,title="Age distribution",color_discrete_sequence=["#7656d6"])),use_container_width=True)
        with f2:
            st.plotly_chart(chart_layout(px.pie(df,names="budget",title="Budget groups",hole=.58)),use_container_width=True)
        st.markdown('<div class="section-title">Customer profiles</div>',unsafe_allow_html=True)
        search=st.text_input("🔎 Search by name, occupation or interest")
        view=df.copy()
        if search:
            view=view[view.astype(str).apply(lambda col:col.str.contains(search,case=False,na=False)).any(axis=1)]
        st.dataframe(view,use_container_width=True,hide_index=True)
        st.download_button("⬇ Export customer profiles CSV",df.to_csv(index=False).encode("utf-8"),"virtual_customers.csv","text/csv")

# ---------- Customer insights: interviews + feedback ----------
elif page == "Customer Insights":
    hero("CUSTOMER VOICE & RATINGS", "Interview and feedback insights", "Explore virtual customer answers and feature ratings together in one place.")
    data=need_data()
    if data:
        interview_tab, feedback_tab = st.tabs(["💬 Interviews", "⭐ Feature Feedback"])
        with interview_tab:
            st.metric("Simulated interviews",len(data["interviews"]))
            query=st.text_input("Search interview answers", key="insight_interview_search")
            items=data["interviews"]
            if query:
                items=[x for x in items if query.lower() in str(x).lower()]
            for item in items[:100]:
                with st.expander(f'{item.get("user","Virtual customer")} · {item.get("question","Research question")}'):
                    st.write(item.get("answer","No response available"))
            st.caption("Interview answers are generated simulations, not statements from real people.")
        with feedback_tab:
            fdf=pd.DataFrame(data["feedback"])
            a,b,c=st.columns(3)
            a.metric("Feedback records",len(fdf))
            b.metric("Average rating",f"{fdf['rating'].mean():.2f}/5")
            c.metric("Features reviewed",fdf["feature"].nunique())
            chosen=st.selectbox("Filter by feature",["All features"]+sorted(fdf["feature"].unique().tolist()))
            shown=fdf if chosen=="All features" else fdf[fdf["feature"]==chosen]
            st.dataframe(shown,use_container_width=True,hide_index=True)
            st.plotly_chart(chart_layout(px.box(shown,x="feature",y="rating",points="all",title="Rating spread by feature",range_y=[0,5])),use_container_width=True)
            st.markdown("#### Add a researcher observation")
            note=st.text_area("Observation / action item",placeholder="Example: Validate the delivery preference with real users.")
            if st.button("Save observation",use_container_width=True):
                if note.strip():
                    save_research_note(data["id"],note)
                    st.success("Observation saved.")
                    st.rerun()
                else:
                    st.warning("Enter an observation first.")
            notes=get_research_notes(data["id"])
            if notes:
                st.markdown("#### Saved observations")
                for text_note,created in notes:
                    st.markdown(f"- **{created}** — {text_note}")
            st.caption("Ratings are synthetic. Researcher observations are notes you enter yourself.")

# ---------- User journeys ----------
elif page == "User Journeys":
    hero("EXPERIENCE MAPPING","Explore user journeys","Follow the simulated steps a customer takes while exploring your product.")
    data=need_data()
    if data:
        journeys=data["journeys"]
        st.metric("🧭 Simulated journeys",len(journeys))
        names=[j["user"] for j in journeys]
        selected=st.selectbox("Choose a virtual customer",names)
        journey=next(j["journey"] for j in journeys if j["user"]==selected)
        st.markdown('<div class="section-title">Journey timeline</div>',unsafe_allow_html=True)
        cols=st.columns(max(1,min(len(journey),6)))
        for i,step in enumerate(journey):
            with cols[i%len(cols)]:
                st.markdown(f'<div class="panel" style="text-align:center"><div style="font-size:22px">{"🟣" if i==0 else "➡️"}</div><div style="font-weight:700;color:#302846;margin-top:8px">{i+1}. {step}</div></div>',unsafe_allow_html=True)
        st.markdown('<div class="note">Journey steps are simulated from the prototype rules; they are not tracked behaviour from real customers.</div>',unsafe_allow_html=True)
        with st.expander("View all journeys as a table"):
            st.dataframe(pd.DataFrame([{"Customer":j["user"],"Journey":" → ".join(j["journey"])} for j in journeys]),use_container_width=True,hide_index=True)

# ---------- Analytics ----------
elif page == "Analytics":
    hero("RESEARCH INTELLIGENCE","Make the results easy to understand","Compare feature performance, ratings and customer segments at a glance.")
    data=need_data()
    if data:
        fdf=pd.DataFrame(data["feedback"]); pdf=pd.DataFrame(data["personas"])
        summary=fdf.groupby("feature",as_index=False)["rating"].mean().sort_values("rating",ascending=False)
        positive=(fdf["rating"]>=4).mean()*100
        a,b,c,d=st.columns(4)
        a.metric("👥 Customers",len(pdf)); b.metric("⭐ Average rating",f'{fdf["rating"].mean():.2f}/5')
        c.metric("👍 Positive ratings",f"{positive:.1f}%"); d.metric("🧪 Features tested",fdf["feature"].nunique())
        left,right=st.columns(2,gap="large")
        with left:
            fig=px.bar(summary,x="rating",y="feature",orientation="h",title="Which features scored highest?",text_auto=".2f",color="rating",color_continuous_scale=["#dcd2fa","#6741d9"],range_x=[0,5])
            fig.update_layout(yaxis={"categoryorder":"total ascending"})
            st.plotly_chart(chart_layout(fig,360),use_container_width=True)
        with right:
            st.plotly_chart(chart_layout(px.histogram(fdf,x="rating",color="feature",barmode="group",title="How were features rated?")),use_container_width=True)
        left2,right2=st.columns(2,gap="large")
        with left2:
            st.plotly_chart(chart_layout(px.pie(pdf,names="behavior",title="Customer behaviour segments",hole=.55)),use_container_width=True)
        with right2:
            budget=pdf.groupby("budget").size().reset_index(name="customers")
            st.plotly_chart(chart_layout(px.bar(budget,x="budget",y="customers",title="Customers by budget group",text_auto=True,color="budget")),use_container_width=True)
        st.markdown('<div class="section-title">Feature scorecard</div>',unsafe_allow_html=True)
        score=summary.rename(columns={"feature":"Product feature","rating":"Average score"})
        score["Average score"]=score["Average score"].round(2)
        st.dataframe(score,use_container_width=True,hide_index=True)
        st.markdown(f'<div class="note">⭐ Highest simulated score: <b>{summary.iloc[0]["feature"]}</b> ({summary.iloc[0]["rating"]:.2f}/5). Lowest simulated score: <b>{summary.iloc[-1]["feature"]}</b> ({summary.iloc[-1]["rating"]:.2f}/5). Use these results to decide what to validate with real users next.</div>',unsafe_allow_html=True)
        st.caption("Charts describe generated simulation patterns. They do not predict sales or prove customer demand.")

# ---------- Research history ----------
elif page == "Research History":
    hero("YOUR STUDY LIBRARY","Research history","Find previously saved experiments and inspect their stored results.")
    experiments=get_experiments()
    if not experiments:
        st.info("No saved studies yet. Create your first one from New Research.")
    else:
        hist=pd.DataFrame(experiments,columns=["Research ID","Product","Virtual customers","Status","Key result","Created at"])
        st.dataframe(hist,use_container_width=True,hide_index=True)
        eid=st.selectbox("Select a research study", [x[0] for x in experiments])
        if st.button("📂 Load selected study",use_container_width=True):
            users,feedback,interviews,journeys=get_experiment_data(eid)
            st.session_state["history_view"]={"users":users,"feedback":feedback,"interviews":interviews,"journeys":journeys}
        if st.session_state.get("history_view"):
            old=st.session_state["history_view"]
            st.write(f'Profiles: {len(old["users"])} · Feedback records: {len(old["feedback"])} · Interviews: {len(old["interviews"])}')
            st.dataframe(pd.DataFrame(old["users"],columns=["Name","Age","Occupation","Interests","Budget","Behaviour","Psychology"]),use_container_width=True,hide_index=True)

# ---------- Reports ----------
elif page == "Reports":
    hero("EXPORT CENTRE","Research reports","Create a shareable PDF summary and download the underlying data.")
    data=need_data()
    if data:
        st.markdown('<div class="panel"><h3 style="color:#302846">📄 PDF research report</h3><p style="color:#817b91">Includes virtual customer profiles, simulated interviews, feature ratings and journeys.</p></div>',unsafe_allow_html=True)
        pdf_bytes=create_pdf(data["product"],data["personas"],data["feedback"],data["interviews"],data["journeys"])
        st.session_state["latest_report_bytes"] = pdf_bytes
        st.session_state["latest_report_name"] = f'{data["product"].replace(" ","_")}_research_report.pdf'
        st.download_button("⬇ Download PDF report",st.session_state["latest_report_bytes"],
                           st.session_state["latest_report_name"],"application/pdf",use_container_width=True)
        if st.button("🗑 Delete last generated report", use_container_width=True):
            st.session_state.pop("latest_report_bytes", None)
            st.session_state.pop("latest_report_name", None)
            st.success("The report copy held by this app session was deleted.")
            st.caption("This cannot delete a file already saved in your computer's Downloads folder.")
            st.rerun()
        st.markdown("#### 📊 Raw research data")
        st.download_button("Download feedback CSV",pd.DataFrame(data["feedback"]).to_csv(index=False).encode("utf-8"),"research_feedback.csv","text/csv",use_container_width=True)
        st.download_button("Download interview data CSV",pd.DataFrame(data["interviews"]).to_csv(index=False).encode("utf-8"),"research_interviews.csv","text/csv",use_container_width=True)
        st.download_button("Download journey data CSV",pd.DataFrame([{"user":j["user"],"journey":" → ".join(j["journey"])} for j in data["journeys"]]).to_csv(index=False).encode("utf-8"),"user_journeys.csv","text/csv",use_container_width=True)
