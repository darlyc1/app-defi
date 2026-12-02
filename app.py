"""Solemne 3: Dashboard de clientes. Ejecutar: streamlit run app.py"""
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from core import (SOURCE_KAGGLE,SOURCE_MIRROR,PRODUCTS,load_csv,prepare_data,
                  quality_report,filter_data,indicators,spend_by_product,group_by_education,
                  registrations_by_month,buyers_by_product)

st.set_page_config(page_title='Customer Insights | Solemne 3',page_icon='📊',layout='wide')
st.title('📊 Customer Insights')
st.write('Dashboard interactivo para explorar las características, compras y respuesta a campañas de clientes.')
st.markdown(f'**Fuente original:** [Customer Personality Analysis — Kaggle]({SOURCE_KAGGLE}) · '
            '**Datos históricos:** los importes no deben interpretarse como pesos chilenos actuales.')

@st.cache_data(show_spinner='Cargando y preparando datos…')
def cached_data(upload_bytes=None):
    """Usa primero el CSV entregado; la URL es solo respaldo si falta el archivo."""
    if upload_bytes is not None:
        import io
        raw = load_csv(io.BytesIO(upload_bytes))
        origin='CSV subido por usuario'
    elif Path(__file__).with_name('marketing_campaign.csv').exists():
        raw = load_csv(Path(__file__).with_name('marketing_campaign.csv'))
        origin='CSV local incluido en proyecto'
    else:
        raw = load_csv(SOURCE_MIRROR)
        origin='Copia pública de GitHub (respaldo en línea)'
    return prepare_data(raw),origin

with st.sidebar:
    st.header('Filtros del dashboard')
    upload=st.file_uploader('CSV opcional (marketing_campaign.csv)',type=['csv'],
                            help='Puedes subir el original si no está guardado en el repositorio.')
try:
    df,origin=cached_data(upload.getvalue() if upload else None)
except Exception as err:
    st.error('No se pudo cargar el dataset. Comprueba que marketing_campaign.csv exista en la carpeta del proyecto.')
    st.exception(err)
    st.stop()

quality=quality_report(df)
with st.sidebar:
    educations=sorted(df['Education'].dropna().astype(str).unique().tolist())
    statuses=sorted(df['Marital_Status'].dropna().astype(str).unique().tolist())
    chosen_ed=st.multiselect('Nivel de estudios',educations,default=educations,
        help='Graduation: título universitario; Master: magíster; PhD: doctorado; 2n Cycle: segundo ciclo; Basic: básica.')
    chosen_status=st.multiselect('Estado civil',statuses,default=statuses,
                                 help='Se conservan los valores originales, incluso categorías poco habituales.')
    numeric_income=df['Income'].dropna()
    min_income,max_income=int(numeric_income.min()),int(numeric_income.max())
    # La escala termina en el percentil 99 de forma predeterminada; opción para incluir extremos.
    income_limit=st.toggle('Incluir ingreso máximo en filtro',value=True)
    suggested_max=max(min_income+1,int(numeric_income.quantile(.99)))
    slider_max=max_income if income_limit else suggested_max
    chosen_income=st.slider('Ingresos entre',min_value=min_income,max_value=slider_max,
                            value=(min_income,slider_max))
    missing_income=st.checkbox('Incluir registros sin ingreso informado',value=True)
    response=st.selectbox('Respondió a campaña',options=['Todos','Sí','No'])
    unusual=st.checkbox('Incluir edades atípicas (en 2014)',value=True)
    years=sorted(df['Año_registro'].dropna().astype(int).unique().tolist())
    chosen_years=st.multiselect('Año de registro del cliente',years,default=years,
        help='La fecha Dt_Customer es la incorporación del cliente, NO la fecha de cada compra.')
    focus=st.radio('Categoría destacada',list(PRODUCTS))
    max_rows=st.number_input('Filas de tabla',min_value=5,max_value=200,value=20,step=5)
    search=st.text_input('Buscar ID de cliente',placeholder='Ej.: 5524')
    st.caption('Los cambios se aplican al instante. Si desactivas el ingreso máximo, el filtro omite los ingresos del 1% superior.')

filtered=filter_data(df,chosen_ed,chosen_status,chosen_income,response,
                     unusual,missing_income,search,chosen_years)
st.info(f'**Datos:** {origin}. **Filtros activos:** {len(filtered):,} de {len(df):,} clientes. '
        f'**Respuesta:** {response}. **Producto destacado:** {focus}.')
tab1,tab2,tab3,tab4,tab5=st.tabs(['📈 Panorama','🧩 Segmentos','📋 Datos','📅 Evolución temporal','🧹 Calidad y método'])

if filtered.empty:
    st.warning('No hay clientes con estos criterios. Amplía uno o más filtros.')
else:
    info=indicators(filtered)
    with tab1:
        a,b,c,d=st.columns(4)
        a.metric('Clientes',f"{info['clientes']:,}")
        b.metric('Gasto promedio',f"{info['gasto_promedio']:,.1f}")
        c.metric('Ingreso promedio',f"{info['ingreso_promedio']:,.0f}" if pd.notna(info['ingreso_promedio']) else 'Sin datos')
        d.metric('Respondieron campaña',f"{info['tasa_respuesta']:.1%}")
        st.caption('Gasto e ingreso en unidades originales del archivo. Todos los indicadores responden a los filtros.')
        spend=spend_by_product(filtered)
        st.plotly_chart(px.bar(spend,x='Producto',y='Gasto',
            title='Gasto total por categoría de producto',labels={'Gasto':'Unidades de gasto'}),
            use_container_width=True)
        st.subheader(f'Categoría destacada: {focus}')
        average=(filtered.groupby('Education',as_index=False)[PRODUCTS[focus]].mean())
        st.plotly_chart(px.bar(average,x='Education',y=PRODUCTS[focus],
            title=f'Gasto promedio en {focus} según educación',
            labels={'Education':'Nivel educativo',PRODUCTS[focus]:'Gasto promedio (unidades originales)'}),
            use_container_width=True)
        left,right=st.columns(2)
        with left:
            zoom=st.checkbox('Mostrar dispersión sin el 1% superior de ingresos',value=True,
                help='Solo modifica este gráfico; no modifica las métricas ni el resto de datos.')
            plot_data=filtered.dropna(subset=['Income','Gasto_total'])
            if zoom and not plot_data.empty:
                plot_data=plot_data.loc[plot_data['Income']<=plot_data['Income'].quantile(.99)]
            st.plotly_chart(px.scatter(plot_data,x='Income',y='Gasto_total',color='Education',
                hover_data=['ID'],title='Relación entre ingreso y gasto',
                labels={'Income':'Ingreso (unidades originales)','Gasto_total':'Gasto (unidades originales)',
                        'Education':'Educación'}),use_container_width=True)
        with right:
            counts=filtered.groupby('Education').size().reset_index(name='Clientes')
            st.plotly_chart(px.pie(counts,names='Education',values='Clientes',
                title='Proporción de clientes por educación'),use_container_width=True)
    with tab2:
        st.subheader('Comparación de grupos educativos')
        st.dataframe(group_by_education(filtered),hide_index=True,use_container_width=True)
        st.write('**Pregunta del análisis:** ¿qué grupos gastan más y cuáles responden con mayor frecuencia a la campaña?')
        st.caption('Una asociación en estos datos no demuestra causalidad. Los segmentos pequeños deben interpretarse con cautela.')
    with tab3:
        show_all=st.checkbox('Mostrar todas las columnas',value=False)
        columns=list(filtered.columns) if show_all else ['ID','Education','Marital_Status','Income','Gasto_total','Compras_total','Respondio_campaña','Dt_Customer']
        shown=filtered[columns].head(int(max_rows)).rename(columns={
            'ID':'Identificación','Education':'Nivel educativo','Marital_Status':'Estado civil',
            'Income':'Ingreso declarado','Gasto_total':'Gasto total (período histórico)',
            'Compras_total':'Número de compras','Respondio_campaña':'Respondió campaña',
            'Dt_Customer':'Fecha de registro'})
        st.dataframe(shown,hide_index=True,use_container_width=True)
        download=filtered.rename(columns={'ID':'Identificación','Response':'Respuesta_binaria_original'})
        st.download_button('📥 Descargar CSV filtrado',data=download.to_csv(index=False).encode('utf-8-sig'),
            file_name='clientes_filtrados.csv',mime='text/csv')

with tab4:
    st.subheader('Inscripciones de clientes por período')
    st.info('Dt_Customer registra cuándo se incorporó el cliente; NO existen fechas individuales de compra. No se puede concluir cuánto compraron por mes.')
    monthly=registrations_by_month(filtered)
    if monthly.empty:
        st.warning('No hay fechas válidas para el filtro seleccionado.')
    else:
        st.plotly_chart(px.line(monthly,x='Mes',y='Clientes registrados',markers=True,
            title='Clientes incorporados por mes',labels={'Mes':'Mes de inscripción','Clientes registrados':'Altas de clientes'}),use_container_width=True)
    st.subheader('Clientes que realizaron algún gasto por producto')
    b=buyers_by_product(filtered)
    st.plotly_chart(px.bar(b,x='Producto',y='Clientes que gastaron',
        title='Clientes con gasto positivo por categoría (no unidades vendidas)'),use_container_width=True)
    st.dataframe(b,hide_index=True,use_container_width=True)
    st.caption('MntWines y otros campos Mnt representan montos de gasto histórico; no contienen cantidades de artículos ni fechas exactas de compras.')

with tab5:
    st.subheader('Calidad de la información')
    st.write(f"**Filas del original:** {quality['registros']:,}; **columnas originales:** 29 "
             f"(más {len(df.columns)-29} variables derivadas); **ingresos no informados:** {quality['ingresos_faltantes']}; "
             f"**IDs duplicados:** {quality['ids_duplicados']}; **fechas inválidas:** {quality['fechas_invalidas']}; "
             f"**edades atípicas:** {quality['edades_atipicas']}.")
    st.write('**Transformaciones:** ingresos y compras a números; fechas a fecha; edad estimada en 2014; '
             'gasto total como suma de seis categorías; compras totales como suma de web, catálogo y tienda; '
             'etiquetas Sí/No; año y mes de registro de clientes.')
    st.write('**Decisiones:** no se reemplazan ingresos ausentes con valores ficticios. Los ingresos faltantes '
             'pueden incluirse o excluirse; las edades atípicas también pueden incluirse o excluirse. '
             'Los valores raros de estado civil se conservan sin recodificarlos automáticamente.')
    st.warning('No se conocen fechas ni unidades individuales de compra: Dt_Customer es fecha de alta; Mnt... es gasto histórico. Los ingresos no se presentan en pesos chilenos. La etiqueta Sí/No es de presentación; el dato original sigue siendo 1/0.')
    st.warning('Este conjunto representa datos históricos, no precios actuales ni una medición psicológica de personalidad.')
    st.markdown(f'**Fuente:** [Kaggle]({SOURCE_KAGGLE}). **Copia pública alternativa:** [GitHub]({SOURCE_MIRROR}).')
