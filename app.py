import streamlit as st
import sqlite3
import pandas as pd
from datetime import date, datetime, timedelta
from pathlib import Path
import html

# ============================================================
# VETERINARIA RÍOS | Sistema privado de gestión veterinaria
# Datos locales SQLite. Acceso inicial mediante código personal.
# ============================================================
APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "veterinaria_rios.db"
ACCESS_CODE = "67423798"

st.set_page_config(
    page_title="Veterinaria Ríos | Gestión integral",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');
:root { --ink:#20333b; --muted:#71838a; --teal:#176b67; --mint:#e8f5f1; --coral:#ef9a83; --cream:#fbf8f2; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:linear-gradient(180deg,#f7fbf9 0%,#fbf8f2 100%); color:var(--ink); }
.block-container { padding-top:1.3rem; padding-bottom:3rem; max-width:1500px; }
section[data-testid="stSidebar"] { background:linear-gradient(180deg,#123f43 0%,#176b67 100%); }
section[data-testid="stSidebar"] * { color:#f5fffb !important; }
section[data-testid="stSidebar"] .stRadio label { padding:7px 10px; border-radius:10px; }
.hero { background:linear-gradient(115deg,#123f43 0%,#176b67 58%,#4a9a88 100%); border-radius:24px; padding:30px 34px; color:white; position:relative; overflow:hidden; box-shadow:0 12px 30px #174c4320; }
.hero h1 {font-family:'Playfair Display',serif; font-size:2.35rem; margin:0; color:white;}
.hero p {color:#e0f3ed; margin:.35rem 0 0 0; font-size:1rem;}
.hero .paw {position:absolute; right:35px; top:0px; font-size:7rem; opacity:.18;}
.eyebrow {text-transform:uppercase; letter-spacing:2px; font-size:.72rem; font-weight:800; color:#bce5d8;}
.section-title {font-family:'Playfair Display',serif; font-size:1.55rem; color:#203b40; margin:.4rem 0 .2rem;}
.subtle {color:#71838a; font-size:.9rem;}
.metric {background:white; border:1px solid #e4eeea; border-radius:18px; padding:18px 20px; box-shadow:0 5px 18px #183c3510; min-height:116px;}
.metric .label {font-size:.78rem; color:#71838a; font-weight:700; text-transform:uppercase; letter-spacing:.7px;}
.metric .value {font-size:2rem; color:#176b67; font-weight:800; margin-top:5px;}
.metric .hint {font-size:.78rem; color:#91a09f;}
.panel {background:white; border:1px solid #e5eeea; border-radius:18px; padding:20px; box-shadow:0 5px 18px #183c350a;}
.pill {display:inline-block; border-radius:99px; padding:5px 11px; background:#e8f5f1; color:#176b67; font-size:.75rem; font-weight:700;}
div.stButton > button {border-radius:12px; border:0; background:#176b67; color:white; font-weight:700; min-height:2.65rem;}
div.stButton > button:hover {background:#124e4b; color:white; border:0;}
div[data-testid="stForm"] {background:white; padding:18px; border:1px solid #e5eeea; border-radius:16px;}
h2,h3 {color:#203b40;}
footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

def db():
    con = sqlite3.connect(DB_PATH, check_same_thread=False)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()
    cur = con.cursor()
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS patients (
      id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, species TEXT, breed TEXT,
      sex TEXT, birth_date TEXT, color TEXT, weight REAL, microchip TEXT, sterilized TEXT,
      allergies TEXT, notes TEXT, owner_name TEXT NOT NULL, owner_phone TEXT,
      owner_email TEXT, owner_address TEXT, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS appointments (
      id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id INTEGER, patient_name TEXT,
      owner_name TEXT, phone TEXT, appointment_date TEXT, appointment_time TEXT,
      reason TEXT, status TEXT DEFAULT 'Pendiente', notes TEXT, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS consultations (
      id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id INTEGER, patient_name TEXT,
      consult_date TEXT, reason TEXT, anamnesis TEXT, exam TEXT, diagnosis TEXT,
      treatment TEXT, prescription TEXT, weight REAL, temperature REAL, next_visit TEXT,
      professional TEXT, notes TEXT, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS vaccines (
      id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id INTEGER, patient_name TEXT,
      vaccine TEXT, application_date TEXT, next_date TEXT, batch TEXT, veterinarian TEXT, notes TEXT
    );
    CREATE TABLE IF NOT EXISTS procedures (
      id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id INTEGER, patient_name TEXT,
      kind TEXT, description TEXT, procedure_date TEXT, medication TEXT, dose TEXT, next_date TEXT, notes TEXT
    );
    CREATE TABLE IF NOT EXISTS inventory (
      id INTEGER PRIMARY KEY AUTOINCREMENT, item TEXT, category TEXT, quantity REAL,
      unit TEXT, min_stock REAL, expiry TEXT, cost REAL, supplier TEXT, notes TEXT
    );
    CREATE TABLE IF NOT EXISTS payments (
      id INTEGER PRIMARY KEY AUTOINCREMENT, payment_date TEXT, patient_name TEXT,
      owner_name TEXT, concept TEXT, amount REAL, method TEXT, notes TEXT
    );
    CREATE TABLE IF NOT EXISTS reminders (
      id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, detail TEXT, due_date TEXT,
      patient_name TEXT, status TEXT DEFAULT 'Pendiente'
    );
    CREATE TABLE IF NOT EXISTS emergencies (
      id INTEGER PRIMARY KEY AUTOINCREMENT, emergency_date TEXT, patient_name TEXT,
      owner_name TEXT, phone TEXT, urgency TEXT, reason TEXT, actions TEXT,
      status TEXT DEFAULT 'Abierta', created_at TEXT
    );
    """)
    con.commit()
    con.close()

def run(sql, params=()):
    con = db()
    cur = con.execute(sql, params)
    con.commit()
    last = cur.lastrowid
    con.close()
    return last

def rows(sql, params=()):
    con = db()
    data = pd.read_sql_query(sql, con, params=params)
    con.close()
    return data

def options_patients():
    df = rows("SELECT id, name FROM patients ORDER BY name")
    return {f"{r['name']} · ID {r['id']}": int(r['id']) for _, r in df.iterrows()}

def header(kicker, title, desc=""):
    st.markdown(f'<div class="eyebrow">{kicker}</div><div class="section-title">{title}</div><div class="subtle">{desc}</div>', unsafe_allow_html=True)

def metric(label, value, hint, emoji):
    st.markdown(f'<div class="metric"><div class="label">{emoji} &nbsp;{label}</div><div class="value">{value}</div><div class="hint">{hint}</div></div>', unsafe_allow_html=True)

def hero():
    st.markdown("""
    <div class="hero">
      <div class="eyebrow">Cuidado, confianza y bienestar animal</div>
      <h1>Veterinaria Ríos</h1>
      <p>Sistema integral de gestión clínica y administrativa</p>
      <div class="paw">🐾</div>
    </div>""", unsafe_allow_html=True)

def login():
    st.markdown("<br>", unsafe_allow_html=True)
    c1,c2,c3 = st.columns([1,1.25,1])
    with c2:
        st.markdown("""
        <div class="hero" style="text-align:center;padding:28px 24px;">
          <div style="font-size:3.5rem">🐾</div>
          <div class="eyebrow">Acceso privado</div>
          <h1 style="font-size:2rem">Veterinaria Ríos</h1>
          <p>Tu espacio profesional de gestión veterinaria</p>
        </div>""", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        with st.form("login_form"):
            st.subheader("🔐 Iniciar sesión")
            code = st.text_input("Código de acceso", type="password", placeholder="Introduce tu código personal")
            ok = st.form_submit_button("Ingresar al sistema", use_container_width=True)
            if ok:
                if code.strip() == ACCESS_CODE:
                    st.session_state.auth = True
                    st.rerun()
                else:
                    st.error("Código incorrecto. Verifica e inténtalo nuevamente.")
        st.caption("Acceso privado de uso personal · Veterinaria Ríos")
        st.warning("Seguridad inicial: el código de acceso es el número proporcionado. Para proteger mejor la información clínica, se recomienda configurar una contraseña adicional antes de usarlo con datos reales.")
    st.stop()

init_db()
if "auth" not in st.session_state:
    st.session_state.auth = False
if not st.session_state.auth:
    login()

with st.sidebar:
    st.markdown("<div style='text-align:center;padding:12px 0 18px'><div style='font-size:3.1rem'>🐾</div><div style='font-size:1.35rem;font-weight:800'>VETERINARIA RÍOS</div><div style='font-size:.75rem;opacity:.8'>GESTIÓN INTEGRAL</div></div>", unsafe_allow_html=True)
    st.markdown("---")
    page = st.radio("MENÚ PRINCIPAL", [
        "🏡 Panel principal", "🐕 Pacientes", "📅 Agenda de citas",
        "🩺 Consultas e historias clínicas", "💉 Vacunas", "🧴 Tratamientos y procedimientos",
        "🥗 Nutrición y control de peso", "📦 Inventario", "💳 Finanzas y pagos",
        "🔔 Recordatorios", "🚨 Emergencias urgentes", "📊 Reportes", "⚙️ Copias de seguridad"
    ])
    st.markdown("---")
    st.caption("Sesión privada activa")
    if st.button("Cerrar sesión", use_container_width=True):
        st.session_state.auth = False
        st.rerun()

# Dashboard
if page == "🏡 Panel principal":
    hero()
    st.markdown("<br>", unsafe_allow_html=True)
    p = rows("SELECT COUNT(*) n FROM patients")["n"][0]
    today = date.today().isoformat()
    ap = rows("SELECT COUNT(*) n FROM appointments WHERE appointment_date=? AND status!='Cancelada'", (today,))["n"][0]
    due = rows("SELECT COUNT(*) n FROM reminders WHERE due_date<=? AND status='Pendiente'", (today,))["n"][0]
    low = rows("SELECT COUNT(*) n FROM inventory WHERE quantity<=min_stock")["n"][0]
    c=st.columns(4)
    for col, args in zip(c, [("Pacientes registrados",p,"Fichas de pacientes","🐶"),("Citas de hoy",ap,today,"🗓️"),("Recordatorios pendientes",due,"Requieren seguimiento","🔔"),("Productos con stock bajo",low,"Revisar inventario","📦")]):
        with col: metric(*args)
    st.markdown("<br>", unsafe_allow_html=True)
    left,right=st.columns([1.25,1])
    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        header("ORGANIZACIÓN DIARIA","Agenda de hoy","Citas registradas para la fecha actual")
        d=rows("SELECT appointment_time AS Hora, patient_name AS Paciente, owner_name AS Responsable, reason AS Motivo, status AS Estado FROM appointments WHERE appointment_date=? ORDER BY appointment_time",(today,))
        if d.empty: st.info("No hay citas registradas para hoy. Puedes añadir una desde Agenda de citas.")
        else: st.dataframe(d,use_container_width=True,hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        header("SEGUIMIENTO","Próximos pendientes","Recordatorios que necesitan atención")
        d=rows("SELECT title AS Recordatorio, due_date AS Fecha, patient_name AS Paciente FROM reminders WHERE status='Pendiente' ORDER BY due_date LIMIT 7")
        if d.empty: st.success("¡Todo al día! No hay recordatorios pendientes.")
        else: st.dataframe(d,use_container_width=True,hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
    st.markdown("<br><div class='subtle'>🐾 Cada ficha reúne la información del paciente, su responsable, antecedentes y seguimiento.</div>",unsafe_allow_html=True)

# Patients
elif page == "🐕 Pacientes":
    header("REGISTRO CLÍNICO","Pacientes","Crea y consulta la ficha individual de cada animal.")
    tab1,tab2=st.tabs(["➕ Registrar paciente","📋 Directorio de pacientes"])
    with tab1:
        with st.form("patient_form",clear_on_submit=True):
            st.subheader("Datos del paciente")
            a,b,c=st.columns(3)
            name=a.text_input("Nombre del animal *")
            species=b.selectbox("Especie",["Perro","Gato","Ave","Conejo","Roedor","Reptil","Otro"])
            breed=c.text_input("Raza")
            d,e,f=st.columns(3)
            sex=d.selectbox("Sexo",["No especificado","Macho","Hembra"])
            birth=e.date_input("Fecha de nacimiento",value=None)
            color=f.text_input("Color / señas particulares")
            g,h,i=st.columns(3)
            weight=g.number_input("Peso actual (kg)",min_value=0.0,step=0.1)
            micro=h.text_input("Microchip / identificación")
            sterilized=i.selectbox("Esterilizado",["No especificado","Sí","No"])
            st.subheader("Responsable / propietario")
            j,k=st.columns(2)
            owner=j.text_input("Nombre del responsable *")
            phone=k.text_input("Teléfono")
            l,m=st.columns(2)
            email=l.text_input("Correo electrónico")
            address=m.text_input("Dirección")
            allergies=st.text_area("Alergias, enfermedades previas o alertas")
            notes=st.text_area("Observaciones generales")
            save=st.form_submit_button("💾 Guardar ficha del paciente",use_container_width=True)
            if save:
                if not name.strip() or not owner.strip(): st.error("Completa el nombre del animal y de su responsable.")
                else:
                    run("""INSERT INTO patients(name,species,breed,sex,birth_date,color,weight,microchip,sterilized,allergies,notes,owner_name,owner_phone,owner_email,owner_address,created_at)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",(name,species,breed,sex,str(birth) if birth else "",color,weight,micro,sterilized,allergies,notes,owner,phone,email,address,datetime.now().isoformat(timespec="minutes")))
                    st.success(f"Ficha de {name} registrada correctamente."); st.rerun()
    with tab2:
        search=st.text_input("🔎 Buscar por nombre, responsable o teléfono")
        df=rows("SELECT id AS ID,name AS Paciente,species AS Especie,breed AS Raza,sex AS Sexo,weight AS 'Peso (kg)',owner_name AS Responsable,owner_phone AS Teléfono FROM patients ORDER BY name")
        if search:
            mask=df.astype(str).apply(lambda col: col.str.contains(search,case=False,na=False)).any(axis=1); df=df[mask]
        st.dataframe(df,use_container_width=True,hide_index=True)
        if not df.empty:
            selected=st.selectbox("Ver ficha completa",df["ID"].tolist(),format_func=lambda x: f"{df.loc[df.ID==x,'Paciente'].iloc[0]} · ID {x}")
            detail=rows("SELECT * FROM patients WHERE id=?",(int(selected),))
            st.json(detail.iloc[0].to_dict(),expanded=True)
            if st.button("🗑️ Eliminar ficha seleccionada"):
                run("DELETE FROM patients WHERE id=?",(int(selected),)); st.warning("Ficha eliminada."); st.rerun()

# Appointments
elif page == "📅 Agenda de citas":
    header("ORGANIZACIÓN","Agenda de citas","Programa consultas, controles, vacunas y procedimientos.")
    patients=options_patients()
    with st.form("appointment_form",clear_on_submit=True):
        if not patients: st.info("Primero registra al menos un paciente.")
        chosen=st.selectbox("Paciente",list(patients.keys()) or ["Sin pacientes"])
        a,b,c=st.columns(3)
        dt=a.date_input("Fecha",value=date.today())
        tm=b.time_input("Hora",value=datetime.now().replace(minute=0,second=0,microsecond=0).time())
        status=c.selectbox("Estado",["Pendiente","Confirmada","Atendida","Cancelada"])
        reason=st.text_input("Motivo de la cita")
        owner=st.text_input("Responsable / teléfono de contacto")
        notes=st.text_area("Notas")
        save=st.form_submit_button("➕ Registrar cita",use_container_width=True)
        if save:
            if patients:
                pid=patients[chosen]
                pat=rows("SELECT name,owner_name,owner_phone FROM patients WHERE id=?",(pid,)).iloc[0]
                run("INSERT INTO appointments(patient_id,patient_name,owner_name,phone,appointment_date,appointment_time,reason,status,notes,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
                    (pid,pat['name'],owner or pat['owner_name'],pat['owner_phone'],str(dt),str(tm),reason,status,notes,datetime.now().isoformat()))
                st.success("Cita registrada."); st.rerun()
    st.markdown("### Calendario de citas")
    filt=st.date_input("Consultar fecha",value=date.today(),key="appointment_filter")
    df=rows("SELECT id AS ID,appointment_time AS Hora,patient_name AS Paciente,owner_name AS Responsable,phone AS Teléfono,reason AS Motivo,status AS Estado,notes AS Notas FROM appointments WHERE appointment_date=? ORDER BY appointment_time",(str(filt),))
    if df.empty: st.info("No hay citas para esta fecha.")
    else:
        st.dataframe(df,use_container_width=True,hide_index=True)
        aid=st.selectbox("Actualizar estado de cita",df.ID.tolist())
        newstatus=st.selectbox("Nuevo estado",["Pendiente","Confirmada","Atendida","Cancelada"],key="new_ap_status")
        if st.button("Actualizar cita"): run("UPDATE appointments SET status=? WHERE id=?",(newstatus,int(aid))); st.success("Estado actualizado."); st.rerun()

# Consultations
elif page == "🩺 Consultas e historias clínicas":
    header("ATENCIÓN MÉDICA","Consultas e historias clínicas","Documenta la atención, hallazgos, diagnóstico y plan clínico.")
    patients=options_patients()
    with st.form("consult_form",clear_on_submit=True):
        if not patients: st.info("Registra primero un paciente.")
        chosen=st.selectbox("Paciente",list(patients.keys()) or ["Sin pacientes"])
        a,b,c=st.columns(3)
        dt=a.date_input("Fecha de consulta",value=date.today())
        weight=b.number_input("Peso (kg)",min_value=0.0,step=.1)
        temp=c.number_input("Temperatura (°C)",min_value=0.0,max_value=50.0,step=.1)
        reason=st.text_input("Motivo de consulta")
        anam=st.text_area("Anamnesis / antecedentes")
        exam=st.text_area("Examen físico y hallazgos")
        diagnosis=st.text_area("Diagnóstico o impresión clínica")
        treatment=st.text_area("Tratamiento / plan terapéutico")
        prescription=st.text_area("Prescripción e indicaciones al responsable")
        d,e=st.columns(2)
        nextv=d.date_input("Próximo control",value=date.today()+timedelta(days=14))
        professional=e.text_input("Profesional responsable",value="Veterinaria Ríos")
        notes=st.text_area("Observaciones adicionales")
        save=st.form_submit_button("💾 Guardar consulta",use_container_width=True)
        if save and patients:
            pid=patients[chosen]; pname=chosen.split(" · ID")[0]
            run("""INSERT INTO consultations(patient_id,patient_name,consult_date,reason,anamnesis,exam,diagnosis,treatment,prescription,weight,temperature,next_visit,professional,notes,created_at)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",(pid,pname,str(dt),reason,anam,exam,diagnosis,treatment,prescription,weight,temp,str(nextv),professional,notes,datetime.now().isoformat()))
            if nextv: run("INSERT INTO reminders(title,detail,due_date,patient_name,status) VALUES(?,?,?,?,?)",("Control veterinario",f"Seguimiento posterior a consulta: {reason}",str(nextv),pname,"Pendiente"))
            st.success("Historia clínica guardada."); st.rerun()
    st.markdown("### Historial de consultas")
    q=st.text_input("Buscar paciente en historias clínicas")
    df=rows("SELECT id AS ID,consult_date AS Fecha,patient_name AS Paciente,reason AS Motivo,diagnosis AS Diagnóstico,weight AS 'Peso kg',next_visit AS 'Próximo control' FROM consultations ORDER BY consult_date DESC")
    if q: df=df[df.astype(str).apply(lambda x:x.str.contains(q,case=False,na=False)).any(axis=1)]
    st.dataframe(df,use_container_width=True,hide_index=True)
    if not df.empty:
        cid=st.selectbox("Abrir consulta",df.ID.tolist())
        st.json(rows("SELECT * FROM consultations WHERE id=?",(int(cid),)).iloc[0].to_dict(),expanded=True)

# Vaccines
elif page == "💉 Vacunas":
    header("PREVENCIÓN","Vacunación","Registra aplicaciones, lotes y próximas dosis.")
    patients=options_patients()
    with st.form("vaccine_form",clear_on_submit=True):
        chosen=st.selectbox("Paciente",list(patients.keys()) or ["Sin pacientes"])
        a,b,c=st.columns(3)
        vaccine=a.text_input("Vacuna aplicada *")
        applied=b.date_input("Fecha de aplicación",value=date.today())
        nextd=c.date_input("Próxima dosis / refuerzo",value=date.today()+timedelta(days=30))
        d,e=st.columns(2); batch=d.text_input("Lote"); vet=e.text_input("Profesional")
        notes=st.text_area("Observaciones")
        save=st.form_submit_button("💉 Registrar vacuna",use_container_width=True)
        if save and patients:
            pid=patients[chosen]; pname=chosen.split(" · ID")[0]
            run("INSERT INTO vaccines(patient_id,patient_name,vaccine,application_date,next_date,batch,veterinarian,notes) VALUES(?,?,?,?,?,?,?,?)",(pid,pname,vaccine,str(applied),str(nextd),batch,vet,notes))
            run("INSERT INTO reminders(title,detail,due_date,patient_name,status) VALUES(?,?,?,?,?)",("Refuerzo de vacuna",vaccine,str(nextd),pname,"Pendiente"))
            st.success("Vacunación registrada."); st.rerun()
    df=rows("SELECT id AS ID,patient_name AS Paciente,vaccine AS Vacuna,application_date AS Aplicación,next_date AS 'Próxima dosis',batch AS Lote FROM vaccines ORDER BY application_date DESC")
    st.dataframe(df,use_container_width=True,hide_index=True)

# Procedures
elif page == "🧴 Tratamientos y procedimientos":
    header("CUIDADO Y SEGUIMIENTO","Tratamientos y procedimientos","Controla desparasitaciones, curaciones, cirugías y otros procedimientos.")
    patients=options_patients()
    with st.form("procedure_form",clear_on_submit=True):
        chosen=st.selectbox("Paciente",list(patients.keys()) or ["Sin pacientes"])
        a,b=st.columns(2); kind=a.selectbox("Tipo",["Desparasitación","Tratamiento","Cirugía","Curación","Baño medicado","Control","Otro"]); dt=b.date_input("Fecha",value=date.today())
        desc=st.text_area("Descripción del procedimiento")
        c,d=st.columns(2); med=c.text_input("Medicamento / producto"); dose=d.text_input("Dosis / indicación")
        nextd=st.date_input("Próximo control (si corresponde)",value=date.today()+timedelta(days=30))
        notes=st.text_area("Observaciones")
        save=st.form_submit_button("Guardar procedimiento",use_container_width=True)
        if save and patients:
            pid=patients[chosen]; pname=chosen.split(" · ID")[0]
            run("INSERT INTO procedures(patient_id,patient_name,kind,description,procedure_date,medication,dose,next_date,notes) VALUES(?,?,?,?,?,?,?,?,?)",(pid,pname,kind,desc,str(dt),med,dose,str(nextd),notes))
            st.success("Procedimiento guardado."); st.rerun()
    df=rows("SELECT id AS ID,patient_name AS Paciente,kind AS Tipo,procedure_date AS Fecha,description AS Descripción,medication AS Producto,dose AS Dosis,next_date AS 'Próximo control' FROM procedures ORDER BY procedure_date DESC")
    st.dataframe(df,use_container_width=True,hide_index=True)

# Nutrition
elif page == "🥗 Nutrición y control de peso":
    header("BIENESTAR ANIMAL","Nutrición y control de peso","Registra mediciones sucesivas para observar la evolución del paciente.")
    patients=options_patients()
    with st.form("nutrition_form",clear_on_submit=True):
        chosen=st.selectbox("Paciente",list(patients.keys()) or ["Sin pacientes"])
        a,b,c=st.columns(3)
        dt=a.date_input("Fecha de medición",value=date.today())
        weight=b.number_input("Peso medido (kg)",min_value=.01,step=.1)
        bcs=c.select_slider("Condición corporal (BCS)",options=[1,2,3,4,5,6,7,8,9],value=5)
        diet=st.text_area("Alimentación actual / dieta indicada")
        portions=st.text_area("Porciones, frecuencia y recomendaciones")
        activity=st.text_area("Actividad física y enriquecimiento")
        goals=st.text_area("Objetivo y plan de seguimiento")
        save=st.form_submit_button("🥗 Guardar control nutricional",use_container_width=True)
        if save and patients:
            pid=patients[chosen]; pname=chosen.split(" · ID")[0]
            run("INSERT INTO consultations(patient_id,patient_name,consult_date,reason,anamnesis,diagnosis,treatment,weight,notes,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)",(pid,pname,str(dt),"Control nutricional",diet,f"BCS: {bcs}/9",f"Alimentación: {portions}. Actividad: {activity}. Objetivos: {goals}",weight,"Registro nutricional",datetime.now().isoformat()))
            st.success("Control nutricional guardado en la historia del paciente."); st.rerun()
    if patients:
        chosen2=st.selectbox("Ver evolución de peso",list(patients.keys()),key="nutrition_view")
        pid=patients[chosen2]
        hist=rows("SELECT consult_date AS Fecha,weight AS 'Peso (kg)',diagnosis AS 'Condición corporal',treatment AS Plan FROM consultations WHERE patient_id=? AND weight>0 ORDER BY consult_date",(pid,))
        if hist.empty: st.info("Todavía no hay controles de peso para este paciente.")
        else:
            st.dataframe(hist,use_container_width=True,hide_index=True)
            st.line_chart(hist.set_index("Fecha")["Peso (kg)"])

# Inventory
elif page == "📦 Inventario":
    header("GESTIÓN INTERNA","Inventario","Controla medicamentos, vacunas, alimentos, insumos y fechas de vencimiento.")
    with st.expander("➕ Añadir producto o insumo",expanded=True):
        with st.form("inventory_form",clear_on_submit=True):
            a,b,c=st.columns(3); item=a.text_input("Producto / insumo *"); cat=b.selectbox("Categoría",["Medicamentos","Vacunas","Alimentos","Higiene","Material médico","Accesorios","Otros"]); qty=c.number_input("Cantidad",min_value=0.0,step=1.0)
            d,e,f=st.columns(3); unit=d.selectbox("Unidad",["unidades","cajas","frascos","kg","g","ml","litros","paquetes"]); minstock=e.number_input("Stock mínimo",min_value=0.0,step=1.0); expiry=f.date_input("Vencimiento",value=None)
            g,h=st.columns(2); cost=g.number_input("Costo unitario (Bs)",min_value=0.0,step=1.0); supplier=h.text_input("Proveedor")
            notes=st.text_area("Notas")
            save=st.form_submit_button("Guardar producto",use_container_width=True)
            if save:
                if item.strip():
                    run("INSERT INTO inventory(item,category,quantity,unit,min_stock,expiry,cost,supplier,notes) VALUES(?,?,?,?,?,?,?,?,?)",(item,cat,qty,unit,minstock,str(expiry) if expiry else "",cost,supplier,notes))
                    st.success("Producto añadido."); st.rerun()
                else: st.error("Escribe el nombre del producto.")
    df=rows("SELECT id AS ID,item AS Producto,category AS Categoría,quantity AS Cantidad,unit AS Unidad,min_stock AS 'Stock mínimo',expiry AS Vencimiento,cost AS 'Costo Bs',supplier AS Proveedor FROM inventory ORDER BY item")
    if not df.empty:
        st.dataframe(df,use_container_width=True,hide_index=True)
        st.markdown("#### Alertas de inventario")
        low=df[df["Cantidad"]<=df["Stock mínimo"]]
        if low.empty: st.success("No hay productos por debajo del stock mínimo.")
        else: st.warning("Productos que requieren reposición"); st.dataframe(low,use_container_width=True,hide_index=True)

# Finance
elif page == "💳 Finanzas y pagos":
    header("ADMINISTRACIÓN","Finanzas y pagos","Registra ingresos y consulta un resumen de movimientos.")
    with st.form("payment_form",clear_on_submit=True):
        a,b=st.columns(2); dt=a.date_input("Fecha",value=date.today()); patient=b.text_input("Paciente")
        c,d=st.columns(2); owner=c.text_input("Responsable"); concept=d.text_input("Concepto (consulta, vacuna, producto...)")
        e,f=st.columns(2); amount=e.number_input("Importe (Bs)",min_value=0.0,step=5.0); method=f.selectbox("Método",["Efectivo","QR","Transferencia","Tarjeta","Otro"])
        notes=st.text_area("Observaciones")
        save=st.form_submit_button("💳 Registrar ingreso",use_container_width=True)
        if save:
            run("INSERT INTO payments(payment_date,patient_name,owner_name,concept,amount,method,notes) VALUES(?,?,?,?,?,?,?)",(str(dt),patient,owner,concept,amount,method,notes))
            st.success("Movimiento registrado."); st.rerun()
    df=rows("SELECT payment_date AS Fecha,patient_name AS Paciente,owner_name AS Responsable,concept AS Concepto,amount AS 'Importe (Bs)',method AS Método FROM payments ORDER BY payment_date DESC")
    st.dataframe(df,use_container_width=True,hide_index=True)
    total=rows("SELECT COALESCE(SUM(amount),0) total FROM payments")["total"][0]
    st.metric("Ingresos registrados",f"Bs {total:,.2f}")

# Reminders
elif page == "🔔 Recordatorios":
    header("SEGUIMIENTO","Recordatorios","Organiza controles, refuerzos, tratamientos y tareas importantes.")
    with st.form("reminder_form",clear_on_submit=True):
        a,b=st.columns(2); title=a.text_input("Título *"); due=b.date_input("Fecha de vencimiento",value=date.today())
        patient=st.text_input("Paciente relacionado (opcional)")
        detail=st.text_area("Detalle")
        save=st.form_submit_button("Crear recordatorio",use_container_width=True)
        if save and title.strip():
            run("INSERT INTO reminders(title,detail,due_date,patient_name,status) VALUES(?,?,?,?,?)",(title,detail,str(due),patient,"Pendiente"))
            st.success("Recordatorio creado."); st.rerun()
    df=rows("SELECT id AS ID,title AS Recordatorio,detail AS Detalle,due_date AS Fecha,patient_name AS Paciente,status AS Estado FROM reminders ORDER BY due_date")
    st.dataframe(df,use_container_width=True,hide_index=True)
    pending=df[df.Estado=="Pendiente"] if not df.empty else df
    if not pending.empty:
        rid=st.selectbox("Marcar como completado",pending.ID.tolist())
        if st.button("✓ Completar recordatorio"):
            run("UPDATE reminders SET status='Completado' WHERE id=?",(int(rid),)); st.success("Recordatorio completado."); st.rerun()

# Emergencies
elif page == "🚨 Emergencias urgentes":
    header("ATENCIÓN PRIORITARIA", "Emergencias urgentes", "Registro rápido y seguimiento de casos que requieren atención inmediata.")
    st.error("🚨 Si el animal presenta dificultad respiratoria, convulsiones, hemorragia intensa, pérdida de conciencia o intoxicación, prioriza la atención veterinaria inmediata.")
    t1,t2=st.tabs(["➕ Registrar emergencia", "📋 Emergencias registradas"])
    with t1:
        with st.form("emergency_form", clear_on_submit=True):
            a,b=st.columns(2)
            patient=a.text_input("Nombre del paciente *")
            owner=b.text_input("Responsable / propietario")
            c,d=st.columns(2)
            phone=c.text_input("Teléfono de contacto")
            urgency=d.selectbox("Nivel de urgencia", ["🔴 Crítica - inmediata", "🟠 Alta - urgente", "🟡 Moderada - prioritaria"])
            reason=st.text_area("Motivo y síntomas observados *")
            actions=st.text_area("Acciones realizadas / indicaciones")
            submitted=st.form_submit_button("🚨 Guardar emergencia", use_container_width=True)
            if submitted:
                if not patient.strip() or not reason.strip(): st.error("Completa el nombre del paciente y el motivo.")
                else:
                    run("INSERT INTO emergencies (emergency_date,patient_name,owner_name,phone,urgency,reason,actions,status,created_at) VALUES (?,?,?,?,?,?,?,?,?)", (datetime.now().isoformat(timespec="minutes"),patient.strip(),owner.strip(),phone.strip(),urgency,reason.strip(),actions.strip(),"Abierta",datetime.now().isoformat(timespec="seconds")))
                    st.success("Emergencia registrada.")
    with t2:
        edf=rows("SELECT id AS ID, emergency_date AS Fecha, patient_name AS Paciente, owner_name AS Responsable, phone AS Teléfono, urgency AS Urgencia, reason AS Motivo, actions AS Acciones, status AS Estado FROM emergencies ORDER BY id DESC")
        if edf.empty: st.info("Todavía no hay emergencias registradas.")
        else:
            st.dataframe(edf,use_container_width=True,hide_index=True)
            open_cases=edf[edf.Estado=="Abierta"]
            if not open_cases.empty:
                eid=st.selectbox("Selecciona una emergencia para cerrar",open_cases.ID.tolist())
                if st.button("✓ Marcar como atendida"):
                    run("UPDATE emergencies SET status='Atendida' WHERE id=?",(int(eid),)); st.success("Caso actualizado."); st.rerun()
            st.download_button("⬇️ Descargar emergencias CSV",edf.to_csv(index=False).encode("utf-8-sig"),file_name=f"emergencias_veterinaria_rios_{date.today().isoformat()}.csv",mime="text/csv")

# Reports
elif page == "📊 Reportes":
    header("INFORMACIÓN Y CONTROL","Reportes","Consulta y descarga información registrada en el sistema.")
    choices={"Pacientes":"patients","Citas":"appointments","Consultas e historias clínicas":"consultations","Vacunas":"vaccines","Tratamientos y procedimientos":"procedures","Inventario":"inventory","Ingresos":"payments","Recordatorios":"reminders","Emergencias":"emergencies"}
    label=st.selectbox("Selecciona un registro",list(choices.keys()))
    df=rows(f"SELECT * FROM {choices[label]} ORDER BY id DESC")
    st.caption(f"{len(df)} registros")
    st.dataframe(df,use_container_width=True,hide_index=True)
    if not df.empty:
        st.download_button("⬇️ Descargar reporte CSV",df.to_csv(index=False).encode("utf-8-sig"),file_name=f"veterinaria_rios_{choices[label]}.csv",mime="text/csv")

# Backup
elif page == "⚙️ Copias de seguridad":
    header("PROTECCIÓN DE DATOS","Copias de seguridad","Descarga una copia de la base de datos para resguardar las fichas.")
    st.markdown('<div class="panel">',unsafe_allow_html=True)
    st.markdown("### 🛡️ Respaldo de la información")
    st.write("Toda la información se guarda en el archivo `veterinaria_rios.db`, junto a esta aplicación, en el equipo donde se ejecuta.")
    if DB_PATH.exists():
        st.download_button("⬇️ Descargar copia de seguridad completa",DB_PATH.read_bytes(),file_name=f"respaldo_veterinaria_rios_{date.today().isoformat()}.db",mime="application/octet-stream",use_container_width=True)
    st.warning("Guarda copias de seguridad periódicas en una ubicación segura. Si cambias de computadora, deberás trasladar también el archivo veterinaria_rios.db.")
    st.markdown("### 🔒 Privacidad")
    st.write("Descarga el respaldo al finalizar cada jornada y guárdalo en tu computadora o Google Drive. Esta versión utiliza SQLite local: en un alojamiento gratuito en la nube los datos pueden perderse al reiniciarse o volver a desplegarse la aplicación. No registres datos clínicos reales en la versión publicada hasta contar con almacenamiento persistente.")
    st.markdown('</div>',unsafe_allow_html=True)

st.markdown("<br><hr><div style='text-align:center;color:#81918f;font-size:.8rem'>🐾 VETERINARIA RÍOS · Sistema privado de gestión · Atención responsable y bienestar animal</div>",unsafe_allow_html=True)
