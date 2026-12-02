"""Lógica verificable de Customer Insights, independiente de Streamlit."""
from pathlib import Path
import pandas as pd

SOURCE_KAGGLE = 'https://www.kaggle.com/datasets/imakash3011/customer-personality-analysis'
SOURCE_MIRROR = 'https://raw.githubusercontent.com/sanathNU/Customer-Personality-Analysis/main/marketing_campaign.csv'
PRODUCTS = {'Vinos':'MntWines','Frutas':'MntFruits','Carnes':'MntMeatProducts',
            'Pescados':'MntFishProducts','Dulces':'MntSweetProducts', 'Productos de oro':'MntGoldProds'}
PURCHASES = ['NumWebPurchases','NumCatalogPurchases','NumStorePurchases']
REQUIRED = {'ID','Year_Birth','Education','Marital_Status','Income','Dt_Customer',
            'Response',*PRODUCTS.values(),*PURCHASES}


def load_csv(source):
    """Carga CSV original separado por TAB, sin asumir que usa comas."""
    frame = pd.read_csv(source, sep='\t')
    missing = REQUIRED - set(frame.columns)
    if missing:
        raise ValueError('Faltan columnas requeridas: '+', '.join(sorted(missing)))
    return frame


def prepare_data(raw):
    """Valida tipos, documenta faltantes y añade indicadores; no inventa valores."""
    df = raw.copy()
    for col in ['Income','Year_Birth','Response',*PRODUCTS.values(),*PURCHASES]:
        df[col] = pd.to_numeric(df[col],errors='coerce')
    df['Dt_Customer'] = pd.to_datetime(df['Dt_Customer'],format='%d-%m-%Y',errors='coerce')
    df['Año_registro'] = df['Dt_Customer'].dt.year.astype('Int64')
    df['Mes_registro'] = df['Dt_Customer'].dt.to_period('M').astype(str)
    df['Respondio_campaña'] = df['Response'].map({1:'Sí',0:'No'}).fillna('Sin información')
    # El dataset histórico cubre altas hasta 2014; edad estimada en 2014, no edad actual.
    df['Edad_en_2014'] = 2014 - df['Year_Birth']
    df['Edad_atipica'] = ~df['Edad_en_2014'].between(18,100)
    df['Gasto_total'] = df[list(PRODUCTS.values())].sum(axis=1,min_count=1)
    df['Compras_total'] = df[PURCHASES].sum(axis=1,min_count=1)
    return df


def quality_report(df):
    return {
        'registros':len(df),'ids_duplicados':int(df['ID'].duplicated().sum()),
        'ingresos_faltantes':int(df['Income'].isna().sum()),
        'fechas_invalidas':int(df['Dt_Customer'].isna().sum()),
        'edades_atipicas':int(df['Edad_atipica'].sum()),
        'columnas':len(df.columns),
    }


def filter_data(df,educations,statuses,income_range,response='Todos',
                include_outliers=False,include_missing_income=False,search_id='',
                years=None):
    mask = df['Education'].isin(educations) & df['Marital_Status'].isin(statuses)
    income_mask = df['Income'].between(income_range[0],income_range[1])
    if include_missing_income:
        income_mask = income_mask | df['Income'].isna()
    mask = mask & income_mask
    if response != 'Todos':
        mask &= df['Response'].eq(1 if response=='Sí' else 0)
    if not include_outliers:
        mask &= ~df['Edad_atipica']
    if years is not None:
        mask &= df['Año_registro'].isin(years)
    if search_id.strip():
        mask &= df['ID'].astype(str).str.contains(search_id.strip(),regex=False,na=False)
    return df.loc[mask].copy()


def indicators(filtered):
    """Devuelve métricas coherentes con los filtros, o None si no hay registros."""
    if filtered.empty:
        return None
    return {'clientes':len(filtered),'gasto_promedio':float(filtered['Gasto_total'].mean()),
            'ingreso_promedio':float(filtered['Income'].mean()),
            'tasa_respuesta':float(filtered['Response'].mean()),
            'gasto_total':float(filtered['Gasto_total'].sum())}


def spend_by_product(filtered):
    return pd.DataFrame({'Producto':list(PRODUCTS),
                         'Gasto':[filtered[c].sum() for c in PRODUCTS.values()]})


def group_by_education(filtered):
    if filtered.empty:
        return pd.DataFrame(columns=['Educación','Clientes','Gasto promedio','Ingreso promedio','Respuesta (%)'])
    result = filtered.groupby('Education',dropna=False).agg(
        Clientes=('ID','size'),Gasto_promedio=('Gasto_total','mean'),
        Ingreso_promedio=('Income','mean'),Tasa_respuesta=('Response','mean')).reset_index()
    result['Tasa_respuesta'] *= 100
    return result.rename(columns={'Education':'Educación','Gasto_promedio':'Gasto promedio',
                                  'Ingreso_promedio':'Ingreso promedio','Tasa_respuesta':'Respuesta (%)'})


def registrations_by_month(filtered):
    """Número de altas de clientes por mes. No son fechas de compras."""
    valid = filtered.dropna(subset=['Dt_Customer']).copy()
    if valid.empty:
        return pd.DataFrame(columns=['Mes','Clientes registrados'])
    counts = valid.groupby(valid['Dt_Customer'].dt.to_period('M')).size()
    result = counts.rename('Clientes registrados').reset_index()
    result.columns = ['Mes','Clientes registrados']
    result['Mes'] = result['Mes'].dt.to_timestamp()
    return result.sort_values('Mes')


def buyers_by_product(filtered):
    """Clientes con gasto positivo por categoría; no cantidad de unidades adquiridas."""
    return pd.DataFrame({'Producto': list(PRODUCTS),
                         'Clientes que gastaron': [(filtered[col] > 0).sum() for col in PRODUCTS.values()],
                         'Gasto registrado': [filtered[col].sum() for col in PRODUCTS.values()]})
