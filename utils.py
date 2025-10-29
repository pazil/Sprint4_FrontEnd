# utils.py - Funções compartilhadas para o dashboard multi-página

import pandas as pd
import numpy as np
import streamlit as st
from pathlib import Path

@st.cache_data
def load_data(path):
    """Carrega e processa os dados com cache para performance"""
    try:
        # Converter caminho relativo para absoluto baseado no diretório do projeto
        if not Path(path).is_absolute():
            # Obter o diretório base do projeto (onde está utils.py)
            base_dir = Path(__file__).parent.resolve()
            # Resolver o caminho completamente (resolve() trata .. automaticamente)
            path = (base_dir / path).resolve()
        else:
            path = Path(path).resolve()
        
        # Verificar se o arquivo existe
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {path}")
        
        df = pd.read_csv(str(path))
        df.drop_duplicates(subset=['id_anuncio'], keep='first', inplace=True)
        df.dropna(subset=['seller_id'], inplace=True)
        df['seller_id'] = df['seller_id'].astype(int)
        
        # Filtrar produtos usados/seminovos se a coluna existir
        if 'usado_seminovo' in df.columns:
            df = df[df['usado_seminovo'] != True].copy()
        
        return df
    except FileNotFoundError as e:
        # Mostrar informações de debug
        base_dir = Path(__file__).parent.resolve()
        expected_path = base_dir / "data/final_grafo/dataset_final_com_grafo.csv"
        st.warning(f"⚠️ Dataset não encontrado em:\n**{path}**\n\nTentando caminho alternativo: **{expected_path}**\nCarregando dados de exemplo...")
        
        # Tentar caminho alternativo direto
        try:
            if expected_path.exists():
                df = pd.read_csv(str(expected_path))
                st.success(f"✅ Dataset carregado de: {expected_path}")
                df.drop_duplicates(subset=['id_anuncio'], keep='first', inplace=True)
                df.dropna(subset=['seller_id'], inplace=True)
                df['seller_id'] = df['seller_id'].astype(int)
                if 'usado_seminovo' in df.columns:
                    df = df[df['usado_seminovo'] != True].copy()
                return df
        except Exception:
            pass
        
        return create_sample_data()
    except Exception as e:
        st.error(f"❌ Erro ao carregar dados: {str(e)}")
        return create_sample_data()

@st.cache_data
def create_sample_data():
    """Cria dados de exemplo para demonstração"""
    np.random.seed(42)
    n_samples = 200
    
    df = pd.DataFrame({
        'id_anuncio': [f'MLB{i:06d}' for i in range(1, n_samples + 1)],
        'seller_id': np.random.randint(1, 30, n_samples),
        'vendedor_nome': [f'Vendedor_{i}' for i in np.random.randint(1, 30, n_samples)],
        'score_de_suspeita': np.random.uniform(0, 10, n_samples),
        'is_fraud_suspect_v2': np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),
        'preco_atual': np.random.uniform(50, 500, n_samples),
        'preco_sugerido_hp': np.random.uniform(100, 600, n_samples),
        'diferenca_preco_perc': np.random.uniform(-0.5, 0.2, n_samples),
        'vendedor_total_transacoes': np.random.randint(10, 1000, n_samples),
        'grafo_comunidade_id': np.random.randint(1, 15, n_samples),
        'grafo_taxa_suspeita_comunidade': np.random.uniform(0, 1, n_samples),
        'power_seller_status': np.random.choice(['Bronze', 'Silver', 'Gold', 'Platinum'], n_samples, p=[0.4, 0.3, 0.2, 0.1]),
        'link_anuncio': [f'https://produto.mercadolivre.com.br/MLB{i:06d}' for i in range(1, n_samples + 1)],
        'flag_fraude_instantanea': np.random.choice([0, 1], n_samples, p=[0.8, 0.2]),
        'flag_vendedor_novo': np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),
        'flag_imagem_reutilizada': np.random.choice([0, 1], n_samples, p=[0.6, 0.4]),
        'flag_reputacao_muito_ruim': np.random.choice([0, 1], n_samples, p=[0.9, 0.1]),
        'flag_preco_muito_baixo': np.random.choice([0, 1], n_samples, p=[0.8, 0.2]),
        'flag_imagem_muito_reutilizada': np.random.choice([0, 1], n_samples, p=[0.9, 0.1]),
        'vendedor_total_vendas': np.random.randint(5, 500, n_samples),
        'vendedor_total_cancelamentos': np.random.randint(0, 50, n_samples),
        'vendedor_taxa_cancelamento': np.random.uniform(0, 0.3, n_samples),
        'vendedor_media_avaliacao': np.random.uniform(3, 5, n_samples),
        'vendedor_num_avaliacoes': np.random.randint(0, 100, n_samples),
        'contagem_reuso_imagem': np.random.randint(0, 20, n_samples),
        'titulo': [f'Cartucho HP {np.random.choice(["Original", "Compatível", "Remanufaturado"])} {np.random.choice(["Preto", "Colorido"])}' for _ in range(n_samples)],
        'descricao': [f'Descrição do produto {i}' for i in range(1, n_samples + 1)]
    })
    
    return df

@st.cache_data
def load_ml_scores():
    """Carrega dados com scores de ML se disponível"""
    # Obter o diretório base do projeto
    base_dir = Path(__file__).parent
    try:
        # Priorizar dataset sem preço (conforme solicitado)
        path = base_dir / "data/datasets_scores/dataset_com_scores_hibridos.csv"
        df_with_scores = pd.read_csv(path)
        return df_with_scores
    except FileNotFoundError:
        try:
            # Fallback para dataset com preço
            path = base_dir / "data/datasets_scores/dataset_com_scores_hibridos_com_preco.csv"
            df_with_scores = pd.read_csv(path)
            return df_with_scores
        except FileNotFoundError:
            return None

def get_risk_categories(df):
    """Categoriza anúncios por nível de risco"""
    df['risk_category'] = pd.cut(
        df['score_de_suspeita'], 
        bins=[0, 3, 6, 8, 10], 
        labels=['Baixo', 'Médio', 'Alto', 'Crítico'],
        include_lowest=True
    )
    return df

def get_seller_metrics(df):
    """Calcula métricas agregadas por vendedor"""
    # Verificar quais colunas existem no dataset
    available_cols = df.columns.tolist()
    
    # Definir agregações baseadas nas colunas disponíveis
    agg_dict = {
        'id_anuncio': 'count',
        'is_fraud_suspect_v2': 'sum',
        'score_de_suspeita': 'mean'
    }
    
    # Adicionar colunas opcionais se existirem
    if 'preco_atual' in available_cols:
        agg_dict['preco_atual'] = 'mean'
    if 'diferenca_preco_perc' in available_cols:
        agg_dict['diferenca_preco_perc'] = 'mean'
    if 'grafo_taxa_suspeita_comunidade' in available_cols:
        agg_dict['grafo_taxa_suspeita_comunidade'] = 'mean'
    if 'vendedor_total_transacoes' in available_cols:
        agg_dict['vendedor_total_transacoes'] = 'first'
    if 'power_seller_status' in available_cols:
        agg_dict['power_seller_status'] = 'first'
    if 'e_loja_oficial' in available_cols:
        agg_dict['e_loja_oficial'] = 'first'
    if 'reputation_level' in available_cols:
        agg_dict['reputation_level'] = 'first'
    
    seller_metrics = df.groupby(['seller_id', 'vendedor_nome']).agg(agg_dict).reset_index()
    
    # Renomear colunas
    rename_dict = {
        'id_anuncio': 'total_anuncios',
        'is_fraud_suspect_v2': 'anuncios_suspeitos',
        'score_de_suspeita': 'score_medio'
    }
    
    if 'preco_atual' in seller_metrics.columns:
        rename_dict['preco_atual'] = 'preco_medio'
    if 'diferenca_preco_perc' in seller_metrics.columns:
        rename_dict['diferenca_preco_perc'] = 'desconto_medio'
    if 'grafo_taxa_suspeita_comunidade' in seller_metrics.columns:
        rename_dict['grafo_taxa_suspeita_comunidade'] = 'risco_comunidade_medio'
    if 'vendedor_total_transacoes' in seller_metrics.columns:
        rename_dict['vendedor_total_transacoes'] = 'total_transacoes'
    if 'power_seller_status' in seller_metrics.columns:
        rename_dict['power_seller_status'] = 'status'
    if 'e_loja_oficial' in seller_metrics.columns:
        rename_dict['e_loja_oficial'] = 'loja_oficial'
    if 'reputation_level' in seller_metrics.columns:
        rename_dict['reputation_level'] = 'reputacao'
    
    seller_metrics = seller_metrics.rename(columns=rename_dict)
    
    # Calcular taxa de suspeita
    seller_metrics['taxa_suspeita'] = (seller_metrics['anuncios_suspeitos'] / seller_metrics['total_anuncios'] * 100).round(1)
    
    return seller_metrics.sort_values('anuncios_suspeitos', ascending=False)

def get_community_metrics(df):
    """Calcula métricas por comunidade"""
    # Filtrar apenas comunidades válidas (não NaN)
    df_communities = df[df['grafo_comunidade_id'].notna()].copy()
    
    if len(df_communities) == 0:
        return pd.DataFrame(columns=['grafo_comunidade_id', 'total_anuncios', 'anuncios_suspeitos', 'score_medio', 'vendedores_unicos', 'taxa_suspeita'])
    
    community_metrics = df_communities.groupby('grafo_comunidade_id').agg({
        'id_anuncio': 'count',
        'is_fraud_suspect_v2': 'sum',
        'score_de_suspeita': 'mean',
        'seller_id': 'nunique'
    }).rename(columns={
        'id_anuncio': 'total_anuncios',
        'is_fraud_suspect_v2': 'anuncios_suspeitos',
        'score_de_suspeita': 'score_medio',
        'seller_id': 'vendedores_unicos'
    }).reset_index()
    
    # Calcular taxa de suspeita
    community_metrics['taxa_suspeita'] = (community_metrics['anuncios_suspeitos'] / community_metrics['total_anuncios'] * 100).round(1)
    
    # Adicionar coluna de score médio (se não existir)
    if 'score_medio' not in community_metrics.columns:
        community_metrics['score_medio'] = 0
    
    return community_metrics.sort_values('taxa_suspeita', ascending=False)
