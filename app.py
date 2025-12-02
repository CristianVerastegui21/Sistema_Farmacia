import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from supabase import create_client
from fpdf import FPDF
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Configuración Supabase
supabase_url = st.secrets["SUPABASE_URL"]
supabase_key = st.secrets["SUPABASE_KEY"]
supabase = create_client(supabase_url, supabase_key)

class PDFReport(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'Reporte de Literatura Científica', 0, 1, 'C')
        self.ln(10)
    
    def chapter_title(self, title):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, title, 0, 1, 'L')
        self.ln(4)
    
    def chapter_body(self, body):
        self.set_font('Arial', '', 12)
        self.multi_cell(0, 10, body)
        self.ln()

def fetch_data(topic=None, date_range=None):
    """Obtiene datos de Supabase"""
    query = supabase.table('papers').select('*')
    
    if topic:
        query = query.ilike('title', f'%{topic}%')
    
    if date_range:
        start_date, end_date = date_range
        query = query.gte('created_at', start_date).lte('created_at', end_date)
    
    response = query.execute()
    return pd.DataFrame(response.data)

def generate_descriptive_stats(df):
    """Genera estadísticas descriptivas"""
    stats = {
        'total_papers': len(df),
        'relevant_papers': len(df[df['relevant'] == 'Sí']),
        'relevance_rate': (len(df[df['relevant'] == 'Sí']) / len(df)) * 100,
        'papers_by_year': df['publication_year'].value_counts().to_dict(),
        'top_authors': df['authors'].explode().value_counts().head(10).to_dict()
    }
    return stats

def create_visualizations(df, stats):
    """Crea visualizaciones interactivas"""
    
    # Gráfico de relevancia
    fig1 = px.pie(
        values=[stats['relevant_papers'], stats['total_papers'] - stats['relevant_papers']],
        names=['Relevantes', 'No relevantes'],
        title='Distribución de Artículos por Relevancia'
    )
    
    # Gráfico temporal
    yearly_counts = pd.DataFrame(list(stats['papers_by_year'].items()), 
                               columns=['Año', 'Cantidad'])
    fig2 = px.line(yearly_counts, x='Año', y='Cantidad', 
                  title='Publicaciones por Año')
    
    return fig1, fig2

def generate_pdf_report(df, stats, visualizations):
    """Genera reporte PDF"""
    pdf = PDFReport()
    pdf.add_page()
    
    # Resumen ejecutivo
    pdf.chapter_title('Resumen Ejecutivo')
    pdf.chapter_body(f"""
    Total de artículos analizados: {stats['total_papers']}
    Artículos relevantes: {stats['relevant_papers']}
    Tasa de relevancia: {stats['relevance_rate']:.2f}%
    Período analizado: Último mes
    """)
    
    # Hallazgos clave
    pdf.chapter_title('Hallazgos Clave')
    relevant_papers = df[df['relevant'] == 'Sí']
    for idx, row in relevant_papers.head(5).iterrows():
        pdf.chapter_body(f"Título: {row['title']}")
        pdf.chapter_body(f"Hallazgos: {row['key_findings']}")
        pdf.ln()
    
    return pdf.output(dest='S').encode('latin1')

# Interfaz Streamlit
def main():
    st.set_page_config(page_title="Monitor Científico", layout="wide")
    st.title("📊 Sistema de Monitorización de Literatura Científica")
    
    # Sidebar para filtros
    with st.sidebar:
        st.header("Filtros")
        topic_filter = st.text_input("Filtrar por tema:")
        date_range = st.date_input(
            "Rango de fechas:",
            value=(datetime.now() - timedelta(days=30), datetime.now())
        )
    
    # Cargar datos
    df = fetch_data(topic_filter, date_range)
    
    if df.empty:
        st.warning("No se encontraron artículos con los filtros aplicados.")
        return
    
    # Estadísticas descriptivas
    stats = generate_descriptive_stats(df)
    
    # Métricas principales
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Artículos", stats['total_papers'])
    with col2:
        st.metric("Artículos Relevantes", stats['relevant_papers'])
    with col3:
        st.metric("Tasa de Relevancia", f"{stats['relevance_rate']:.1f}%")
    
    # Visualizaciones
    fig1, fig2 = create_visualizations(df, stats)
    
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(fig1, use_container_width=True)
    with col2:
        st.plotly_chart(fig2, use_container_width=True)
    
    # Tabla de artículos
    st.subheader("Artículos Analizados")
    display_df = df[['title', 'authors', 'publication_year', 'relevant']]
    st.dataframe(display_df, use_container_width=True)
    
    # Generar reporte PDF
    if st.button("📄 Generar Reporte PDF"):
        pdf_data = generate_pdf_report(df, stats, [fig1, fig2])
        st.download_button(
            label="Descargar Reporte PDF",
            data=pdf_data,
            file_name=f"reporte_cientifico_{datetime.now().strftime('%Y%m%d')}.pdf",
            mime="application/pdf"
        )

if __name__ == "__main__":
 main()