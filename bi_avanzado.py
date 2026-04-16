#!/usr/bin/env python3
"""
Módulo BI Avanzado - Análisis Predictivo y Minería de Datos
Implementa: PCA, K-Means, Random Forest, OLAP, ETL
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional

# Machine Learning
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, DBSCAN
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, mean_squared_error, silhouette_score
from sklearn.linear_model import LinearRegression
import warnings
warnings.filterwarnings('ignore')


class BIAvanzado:
    """Clase para análisis BI: PCA, clustering, predicción, OLAP"""
    
    def __init__(self, user_data: dict):
        self.user_data = user_data
        self.scaler = StandardScaler()
        self.pca_model = None
        self.clustering_model = None
        self.prediction_model = None
        
    # ETL: Extract, Transform, Load
    def extract_data(self) -> pd.DataFrame:
        """Extrae y valida datos de movimientos financieros"""
        movimientos = self.user_data.get('movimientos', [])
        if not movimientos:
            return pd.DataFrame()
        
        df = pd.DataFrame(movimientos)
        
        # Validación y limpieza
        df = df.dropna(subset=['monto', 'fecha', 'tipo'])
        df['fecha_dt'] = pd.to_datetime(df['fecha'], errors='coerce')
        df = df.dropna(subset=['fecha_dt'])
        df['monto'] = pd.to_numeric(df['monto'], errors='coerce')
        df = df[df['monto'] > 0]
        
        # Transformación
        df['mes'] = df['fecha_dt'].dt.to_period('M')
        df['dia_semana'] = df['fecha_dt'].dt.dayofweek
        df['es_fin_mes'] = df['fecha_dt'].dt.is_month_end
        df['monto_signed'] = df.apply(
            lambda row: row['monto'] if row['tipo'] == 'Ingreso' else -row['monto'],
            axis=1
        )
        
        return df
    
    def transform_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Transforma datos agregando features temporales"""
        if df.empty:
            return df
        
        # Agregaciones temporales
        df_monthly = df.groupby('mes').agg({
            'monto_signed': 'sum',
            'monto': lambda x: df[df['tipo'] == 'Ingreso']['monto'].sum() if len(df[df['tipo'] == 'Ingreso']) > 0 else 0
        }).reset_index()
        
        # Features para ML
        df['es_ingreso'] = (df['tipo'] == 'Ingreso').astype(int)
        df['es_gasto'] = (df['tipo'] == 'Gasto').astype(int)
        df['monto_log'] = np.log1p(df['monto'])
        
        return df
    
    def load_to_olap(self, df: pd.DataFrame) -> Dict:
        """Construye cubo OLAP con dimensiones: tiempo, categoría, tipo"""
        if df.empty:
            return {}
        
        cubo = {
            'hechos': [],
            'dimensiones': {
                'tiempo': {},
                'categoria': {},
                'tipo': {}
            }
        }
        
        # Dimensión Tiempo
        for mes in df['mes'].unique():
            mes_str = str(mes)
            cubo['dimensiones']['tiempo'][mes_str] = {
                'año': mes.year,
                'mes': mes.month,
                'trimestre': (mes.month - 1) // 3 + 1
            }
        
        # Dimensión Categoría
        for cat in df['categoria'].unique():
            cubo['dimensiones']['categoria'][cat] = {
                'nombre': cat,
                'tipo_clasificacion': self._clasificar_categoria(cat)
            }
        
        # Dimensión Tipo
        cubo['dimensiones']['tipo']['Ingreso'] = {'signo': 1}
        cubo['dimensiones']['tipo']['Gasto'] = {'signo': -1}
        
        # Hechos (transacciones)
        for _, row in df.iterrows():
            cubo['hechos'].append({
                'tiempo': str(row['mes']),
                'categoria': row['categoria'],
                'tipo': row['tipo'],
                'monto': float(row['monto']),
                'monto_signed': float(row['monto_signed'])
            })
        
        return cubo
    
    def _clasificar_categoria(self, categoria: str) -> str:
        """Clasificación de categorías"""
        necesarias = ['Alimentación', 'Transporte', 'Vivienda', 'Servicios', 'Salud']
        if categoria in necesarias:
            return 'Necesario'
        elif categoria == 'Ahorro':
            return 'Objetivo'
        elif categoria == 'Educación':
            return 'Inversión'
        else:
            return 'Variable'
    
    # PCA: Reducción de dimensionalidad
    def aplicar_pca(self, df: pd.DataFrame, n_components: int = 3) -> Tuple[pd.DataFrame, PCA]:
        """Aplica PCA para reducir dimensiones y eliminar ruido"""
        if df.empty or len(df) < n_components:
            return pd.DataFrame(), None
        
        # Preparar features numéricas
        features = ['monto', 'monto_log', 'dia_semana', 'es_fin_mes', 'es_ingreso', 'es_gasto']
        features_disponibles = [f for f in features if f in df.columns]
        
        if len(features_disponibles) < 2:
            return pd.DataFrame(), None
        
        X = df[features_disponibles].fillna(0)
        
        # Estandarizar
        X_scaled = self.scaler.fit_transform(X)
        
        # Aplicar PCA
        self.pca_model = PCA(n_components=min(n_components, len(features_disponibles)))
        X_pca = self.pca_model.fit_transform(X_scaled)
        
        # Crear DataFrame con componentes principales
        pca_df = pd.DataFrame(
            X_pca,
            columns=[f'PC{i+1}' for i in range(X_pca.shape[1])]
        )
        
        # Agregar información de varianza explicada
        varianza_explicada = self.pca_model.explained_variance_ratio_
        
        return pca_df, self.pca_model
    
    def obtener_insights_pca(self, pca_model: PCA) -> Dict:
        """Obtener insights de PCA"""
        if pca_model is None:
            return {}
        
        return {
            'varianza_explicada': pca_model.explained_variance_ratio_.tolist(),
            'varianza_total': float(np.sum(pca_model.explained_variance_ratio_)),
            'componentes_principales': pca_model.n_components_,
            'reduccion_dimensiones': f"De {pca_model.n_features_in_} a {pca_model.n_components_} dimensiones"
        }
    
    # Minería de Datos: Clustering y Clasificación
    def clustering_gastos(self, df: pd.DataFrame, n_clusters: int = 3) -> Dict:
        """Agrupa gastos similares usando K-Means"""
        if df.empty:
            return {}
        
        gastos = df[df['tipo'] == 'Gasto'].copy()
        if len(gastos) < n_clusters:
            return {}
        
        # Features para clustering
        features = ['monto', 'dia_semana']
        X = gastos[features].fillna(0)
        
        if len(X) < n_clusters:
            return {}
        
        # Estandarizar
        X_scaled = self.scaler.fit_transform(X)
        
        # K-Means
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        clusters = kmeans.fit_predict(X_scaled)
        
        gastos['cluster'] = clusters
        
        # Análisis de clusters
        cluster_analysis = {}
        for i in range(n_clusters):
            cluster_data = gastos[gastos['cluster'] == i]
            cluster_analysis[f'Cluster {i+1}'] = {
                'cantidad': len(cluster_data),
                'monto_promedio': float(cluster_data['monto'].mean()),
                'monto_total': float(cluster_data['monto'].sum()),
                'categorias_frecuentes': cluster_data['categoria'].value_counts().head(3).to_dict()
            }
        
        # Score de silueta
        silhouette = silhouette_score(X_scaled, clusters) if len(set(clusters)) > 1 else 0
        
        return {
            'clusters': cluster_analysis,
            'silhouette_score': float(silhouette),
            'centroides': kmeans.cluster_centers_.tolist(),
            'total_gastos': len(gastos)
        }
    
    def clasificar_patrones_gasto(self, df: pd.DataFrame) -> Dict:
        """Clasifica gastos como normal, alto o bajo usando z-scores"""
        if df.empty or len(df) < 10:
            return {}
        
        gastos = df[df['tipo'] == 'Gasto'].copy()
        if len(gastos) < 10:
            return {}
        
        # Calcular estadísticas por categoría
        stats_por_categoria = gastos.groupby('categoria')['monto'].agg(['mean', 'std']).reset_index()
        stats_por_categoria.columns = ['categoria', 'media', 'desviacion']
        
        # Clasificar cada gasto
        def clasificar_gasto(row):
            cat_stats = stats_por_categoria[stats_por_categoria['categoria'] == row['categoria']]
            if cat_stats.empty:
                return 'Normal'
            
            media = cat_stats['media'].iloc[0]
            std = cat_stats['desviacion'].iloc[0]
            
            if pd.isna(std) or std == 0:
                return 'Normal'
            
            z_score = (row['monto'] - media) / std
            
            if z_score > 1.5:
                return 'Alto'
            elif z_score < -1.5:
                return 'Bajo'
            else:
                return 'Normal'
        
        gastos['patron'] = gastos.apply(clasificar_gasto, axis=1)
        
        return {
            'patrones': gastos['patron'].value_counts().to_dict(),
            'gastos_atipicos': len(gastos[gastos['patron'] == 'Alto']),
            'gastos_bajos': len(gastos[gastos['patron'] == 'Bajo']),
            'gastos_normales': len(gastos[gastos['patron'] == 'Normal'])
        }
    
    def regresion_flujo_futuro(self, df: pd.DataFrame, meses: int = 6) -> Dict:
        """Predice flujo financiero futuro con Random Forest"""
        if df.empty or len(df) < 6:
            return {}
        
        # Agregar por mes
        df_monthly = df.groupby('mes').agg({
            'monto_signed': 'sum',
            'monto': lambda x: df[df['tipo'] == 'Ingreso']['monto'].sum() if len(df[df['tipo'] == 'Ingreso']) > 0 else 0
        }).reset_index()
        
        if len(df_monthly) < 3:
            return {}
        
        # Crear features temporales
        df_monthly = df_monthly.sort_values('mes')
        df_monthly['mes_num'] = range(len(df_monthly))
        df_monthly['flujo_anterior'] = df_monthly['monto_signed'].shift(1).fillna(0)
        df_monthly['promedio_movil'] = df_monthly['monto_signed'].rolling(window=3, min_periods=1).mean()
        
        # Preparar datos para modelo
        X = df_monthly[['mes_num', 'flujo_anterior', 'promedio_movil']].fillna(0)
        y = df_monthly['monto_signed'].values
        
        if len(X) < 3:
            return {}
        
        # Entrenar modelo
        model = RandomForestRegressor(n_estimators=100, random_state=42, max_depth=5)
        model.fit(X, y)
        
        # Predicciones futuras
        ultimo_mes = df_monthly['mes_num'].max()
        predicciones = []
        
        flujo_anterior = y[-1] if len(y) > 0 else 0
        promedio_movil = df_monthly['promedio_movil'].iloc[-1] if len(df_monthly) > 0 else 0
        
        for i in range(1, meses + 1):
            mes_futuro = ultimo_mes + i
            X_pred = np.array([[mes_futuro, flujo_anterior, promedio_movil]])
            pred = model.predict(X_pred)[0]
            
            predicciones.append({
                'mes': mes_futuro,
                'flujo_predicho': float(pred),
                'confianza': 'Alta' if i <= 3 else 'Media'
            })
            
            flujo_anterior = pred
            promedio_movil = (promedio_movil * 2 + pred) / 3
        
        # Métricas del modelo
        y_pred_train = model.predict(X)
        mse = mean_squared_error(y, y_pred_train)
        r2 = model.score(X, y)
        
        return {
            'predicciones': predicciones,
            'metricas': {
                'mse': float(mse),
                'r2_score': float(r2),
                'importancia_features': {
                    'mes_num': float(model.feature_importances_[0]),
                    'flujo_anterior': float(model.feature_importances_[1]),
                    'promedio_movil': float(model.feature_importances_[2])
                }
            }
        }
    
    # Análisis Predictivo
    def predecir_riesgo_endeudamiento(self, user_data: dict) -> Dict:
        """Calcula riesgo de endeudamiento basado en ratios financieros"""
        ingresos = user_data.get('ingresos', 0)
        deudas = user_data.get('deudas', [])
        movimientos = user_data.get('movimientos', [])
        
        if ingresos == 0 or not movimientos:
            return {}
        
        # Calcular features
        df = pd.DataFrame(movimientos)
        if df.empty:
            return {}
        
        gastos_mensuales = df[df['tipo'] == 'Gasto']['monto'].sum() / max(1, len(df[df['tipo'] == 'Gasto'].groupby(df['fecha'].str[:7])))
        pagos_deuda = sum(d.get('pago_mensual', 0) for d in deudas)
        
        # Features para el modelo
        ratio_gasto = gastos_mensuales / ingresos if ingresos > 0 else 0
        ratio_deuda = pagos_deuda / ingresos if ingresos > 0 else 0
        ratio_total = ratio_gasto + ratio_deuda
        
        # Clasificación de riesgo (reglas de negocio)
        if ratio_total > 0.8:
            riesgo = 'Crítico'
            probabilidad = 0.9
        elif ratio_total > 0.6:
            riesgo = 'Alto'
            probabilidad = 0.7
        elif ratio_total > 0.4:
            riesgo = 'Moderado'
            probabilidad = 0.5
        else:
            riesgo = 'Bajo'
            probabilidad = 0.2
        
        # Predicción a 3 meses
        tendencia = self._calcular_tendencia_gastos(df)
        riesgo_futuro = riesgo
        
        if tendencia > 0.1:  # Gastos aumentando
            if riesgo == 'Bajo':
                riesgo_futuro = 'Moderado'
            elif riesgo == 'Moderado':
                riesgo_futuro = 'Alto'
            elif riesgo == 'Alto':
                riesgo_futuro = 'Crítico'
        
        return {
            'riesgo_actual': riesgo,
            'riesgo_futuro_3meses': riesgo_futuro,
            'probabilidad': float(probabilidad),
            'ratio_gasto': float(ratio_gasto),
            'ratio_deuda': float(ratio_deuda),
            'ratio_total': float(ratio_total),
            'tendencia_gastos': float(tendencia),
            'recomendaciones': self._generar_recomendaciones_riesgo(riesgo, ratio_total)
        }
    
    def _calcular_tendencia_gastos(self, df: pd.DataFrame) -> float:
        """Calcular tendencia de gastos (positivo = aumentando)"""
        if df.empty:
            return 0.0
        
        gastos = df[df['tipo'] == 'Gasto'].copy()
        if len(gastos) < 3:
            return 0.0
        
        gastos['fecha_dt'] = pd.to_datetime(gastos['fecha'])
        gastos_mensuales = gastos.groupby(gastos['fecha_dt'].dt.to_period('M'))['monto'].sum()
        
        if len(gastos_mensuales) < 2:
            return 0.0
        
        # Calcular pendiente
        x = np.arange(len(gastos_mensuales))
        y = gastos_mensuales.values
        pendiente = np.polyfit(x, y, 1)[0]
        
        # Normalizar
        promedio = np.mean(y)
        if promedio > 0:
            return pendiente / promedio
        return 0.0
    
    def _generar_recomendaciones_riesgo(self, riesgo: str, ratio: float) -> List[str]:
        """Generar recomendaciones basadas en riesgo"""
        recomendaciones = []
        
        if riesgo == 'Crítico':
            recomendaciones.append("URGENTE: Reducir gastos inmediatamente. Busca asesoría financiera.")
            recomendaciones.append("Considera consolidar deudas o negociar plazos.")
        elif riesgo == 'Alto':
            recomendaciones.append("Reduce gastos no esenciales en al menos 20%.")
            recomendaciones.append("Prioriza pagos de deudas con mayor tasa de interés.")
        elif riesgo == 'Moderado':
            recomendaciones.append("Mantén control sobre tus gastos. Evita nuevas deudas.")
            recomendaciones.append("Aumenta tu capacidad de ahorro gradualmente.")
        else:
            recomendaciones.append("Excelente control financiero. Mantén esta disciplina.")
            recomendaciones.append("Considera aumentar tus inversiones.")
        
        return recomendaciones
    
    # OLAP: Análisis Multidimensional
    def consulta_olap(self, cubo: Dict, dimensiones: List[str], medida: str = 'monto') -> pd.DataFrame:
        """Consulta el cubo OLAP por dimensiones especificadas"""
        if not cubo or 'hechos' not in cubo:
            return pd.DataFrame()
        
        df = pd.DataFrame(cubo['hechos'])
        
        if df.empty:
            return pd.DataFrame()
        
        # Agregación según dimensiones solicitadas
        groupby_cols = [d for d in dimensiones if d in df.columns]
        
        if not groupby_cols:
            return pd.DataFrame()
        
        # Agregar medidas
        agregaciones = {
            medida: ['sum', 'mean', 'count'] if medida in df.columns else {}
        }
        
        if medida in df.columns:
            resultado = df.groupby(groupby_cols)[medida].agg(['sum', 'mean', 'count']).reset_index()
            resultado.columns = groupby_cols + [f'{medida}_total', f'{medida}_promedio', 'cantidad']
        else:
            resultado = df.groupby(groupby_cols).size().reset_index(name='cantidad')
        
        return resultado
    
    def drill_down(self, cubo: Dict, dimension: str, valor: str) -> Dict:
        """Drill-down: desglosa datos a mayor detalle"""
        if not cubo or 'hechos' not in cubo:
            return {}
        
        df = pd.DataFrame(cubo['hechos'])
        if df.empty or dimension not in df.columns:
            return {}
        
        # Filtrar por valor
        df_filtrado = df[df[dimension] == valor]
        
        return {
            'dimension': dimension,
            'valor': valor,
            'total_registros': len(df_filtrado),
            'resumen': df_filtrado.describe().to_dict() if not df_filtrado.empty else {}
        }
    
    def roll_up(self, cubo: Dict, dimension: str) -> Dict:
        """Roll-up: agrega datos a nivel superior"""
        if not cubo or 'hechos' not in cubo:
            return {}
        
        df = pd.DataFrame(cubo['hechos'])
        if df.empty:
            return {}
        
        # Agregación por dimensión
        if dimension == 'tiempo':
            df['año'] = pd.to_datetime(df['tiempo']).dt.year
            resultado = df.groupby('año')['monto'].agg(['sum', 'mean', 'count']).to_dict()
        elif dimension == 'categoria':
            resultado = df.groupby('categoria')['monto'].agg(['sum', 'mean', 'count']).to_dict()
        else:
            resultado = df.groupby(dimension)['monto'].agg(['sum', 'mean', 'count']).to_dict()
        
        return resultado
    
    # Análisis completo integrado
    def analisis_completo(self) -> Dict:
        """Ejecuta análisis completo: ETL, PCA, clustering, predicción, OLAP"""
        # ETL
        df = self.extract_data()
        if df.empty:
            return {'error': 'No hay datos suficientes'}
        
        df = self.transform_data(df)
        cubo = self.load_to_olap(df)
        
        # PCA
        pca_df, pca_model = self.aplicar_pca(df, n_components=3)
        insights_pca = self.obtener_insights_pca(pca_model) if pca_model else {}
        
        # Minería de Datos
        clustering = self.clustering_gastos(df, n_clusters=3)
        patrones = self.clasificar_patrones_gasto(df)
        regresion = self.regresion_flujo_futuro(df, meses=6)
        
        # Análisis Predictivo
        riesgo = self.predecir_riesgo_endeudamiento(self.user_data)
        
        # OLAP
        consulta_tiempo = self.consulta_olap(cubo, ['tiempo'], 'monto') if cubo else pd.DataFrame()
        consulta_categoria = self.consulta_olap(cubo, ['categoria'], 'monto') if cubo else pd.DataFrame()
        
        return {
            'etl': {
                'registros_procesados': len(df),
                'calidad_datos': self._calcular_calidad_datos(df),
                'cubo_olap': {
                    'hechos': len(cubo.get('hechos', [])),
                    'dimensiones': len(cubo.get('dimensiones', {}))
                } if cubo else {}
            },
            'pca': insights_pca,
            'mineria_datos': {
                'clustering': clustering,
                'patrones_gasto': patrones,
                'regresion_flujo': regresion
            },
            'analisis_predictivo': riesgo,
            'olap': {
                'por_tiempo': consulta_tiempo.to_dict('records') if not consulta_tiempo.empty else [],
                'por_categoria': consulta_categoria.to_dict('records') if not consulta_categoria.empty else []
            },
            'timestamp': datetime.now().isoformat()
        }
    
    def _calcular_calidad_datos(self, df: pd.DataFrame) -> Dict:
        """Calcular métricas de calidad de datos"""
        if df.empty:
            return {}
        
        total = len(df)
        completos = df.notna().all(axis=1).sum()
        duplicados = df.duplicated().sum()
        
        return {
            'completitud': float(completos / total) if total > 0 else 0,
            'duplicados': int(duplicados),
            'registros_validos': int(completos),
            'total_registros': int(total)
        }


