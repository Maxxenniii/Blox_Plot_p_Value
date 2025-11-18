import os
import sys
import json
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import re
import hashlib

def calcular_metricas_texto(texto):
   
    if not texto or not isinstance(texto, str):
        return 0, 0
    

    palavras = re.findall(r'\b\w+\b', texto.lower())
    
    if not palavras:
        return 0, 0

    complexidade = sum(len(palavra) for palavra in palavras) / len(palavras)
    
 
    diversidade = len(set(palavras)) / len(palavras)
    
    return complexidade, diversidade

def extrair_texto_recursivamente(obj):
    """
    Extrai texto recursivamente de estruturas JSON complexas
    """
    textos = []
    
    if isinstance(obj, str):
        textos.append(obj)
    elif isinstance(obj, dict):
        for key, value in obj.items():
   
            if key not in ['mapeamento_frases', 'links', 'titulo', 'comando_tematico']:
                textos.extend(extrair_texto_recursivamente(value))
    elif isinstance(obj, list):
        for item in obj:
            textos.extend(extrair_texto_recursivamente(item))
    elif obj is not None:
        textos.append(str(obj))
    
    return textos

def processar_comando_tematico(comando_tematico):
   
    try:
        if comando_tematico is None:
            return ""
        

        if isinstance(comando_tematico, str):
            return comando_tematico
        

        textos = extrair_texto_recursivamente(comando_tematico)
        

        texto_completo = ' '.join(textos)
        
 
        texto_completo = re.sub(r'\s+', ' ', texto_completo).strip()
        
        return texto_completo
    
    except Exception as e:
        print(f"Erro ao processar comando temático: {e}")
        return ""

def processar_redacao(redacao):

    try:
        if redacao is None:
            return ""
  
        if isinstance(redacao, str):
            return redacao
        
      
        if isinstance(redacao, dict):
            textos = []
            for key in sorted(redacao.keys(), key=lambda x: int(x) if x.isdigit() else x):
                textos.append(redacao[key])
            return ' '.join(textos)
        
    
        textos = extrair_texto_recursivamente(redacao)
        texto_completo = ' '.join(textos)
        texto_completo = re.sub(r'\s+', ' ', texto_completo).strip()
        
        return texto_completo
    
    except Exception as e:
        print(f"Erro ao processar redação: {e}")
        return ""

def gerar_hash_redacao(redacao_texto):
   
    if not redacao_texto:
        return None
    
  
    texto_normalizado = re.sub(r'\s+', ' ', redacao_texto.strip().lower())
    
    # Gerar hash MD5
    return hashlib.md5(texto_normalizado.encode('utf-8')).hexdigest()

def extrair_metricas_por_redacao(pasta, is_oneshot=False):
  
   
    metricas_por_redacao = {}
    
  
    if not os.path.exists(pasta):
        print(f"ERRO: Pasta não encontrada: {pasta}")
        return metricas_por_redacao
    
    print(f"Processando pasta: {pasta}")
    arquivos_processados = 0
    arquivos_validos = 0
    
    for arquivo in os.listdir(pasta):
        if arquivo.endswith('.json'):
            caminho_arquivo = os.path.join(pasta, arquivo)
            arquivos_processados += 1
            
            try:
                with open(caminho_arquivo, 'r', encoding='utf-8') as f:
                    dados = json.load(f)
             
                redacao = None
                for chave_redacao in ['redacao', 'redação', 'texto', 'essay', 'redacao_original']:
                    if chave_redacao in dados:
                        redacao = dados[chave_redacao]
                        break
                
                if not redacao:
                    print(f"  AVISO: {arquivo} não tem redação, pulando...")
                    continue
           
                texto_redacao = processar_redacao(redacao)
                
                if not texto_redacao or len(texto_redacao.strip()) < 50:
                    print(f"  AVISO: {arquivo} tem redação muito curta, pulando...")
                    continue
             
                hash_redacao = gerar_hash_redacao(texto_redacao)
                if not hash_redacao:
                    continue
                
   
                comando_tematico = None
                for chave_comando in ['comando_tematico', 'comandoTematico', 'command_theme', 'Comando Temático']:
                    if chave_comando in dados:
                        comando_tematico = dados[chave_comando]
                        break
                
                if not comando_tematico:
                    print(f"  AVISO: {arquivo} não tem comando temático, pulando...")
                    continue
                

                texto_comando = processar_comando_tematico(comando_tematico)
                
                if not texto_comando or len(texto_comando.strip()) < 10:
                    print(f"  AVISO: {arquivo} tem comando temático muito curto, pulando...")
                    continue
                
   
                complexidade, diversidade = calcular_metricas_texto(texto_comando)
                
                if complexidade > 0 and diversidade > 0:  
           
                    titulo = dados.get('titulo', 'Sem título')
                    
                    metricas_por_redacao[hash_redacao] = {
                        'complexidade': complexidade,
                        'diversidade': diversidade,
                        'arquivo': arquivo,
                        'titulo': titulo,
                        'texto_redacao': texto_redacao[:100] + "..." if len(texto_redacao) > 100 else texto_redacao,
                        'texto_comando': texto_comando[:100] + "..." if len(texto_comando) > 100 else texto_comando,
                        'is_oneshot': is_oneshot
                    }
                    arquivos_validos += 1
                    
            except Exception as e:
                print(f"  ERRO ao processar {arquivo}: {e}")
                continue
    
    print(f"  Arquivos processados: {arquivos_processados}")
    print(f"  Arquivos válidos: {arquivos_validos}")
    print(f"  Redações únicas: {len(metricas_por_redacao)}")
    
    return metricas_por_redacao

def extrair_metricas_pareadas_por_redacao():
  

    pasta_sintetico = "C:/Users/Maxine/Downloads/IC/ChatgptTurbo"
    pasta_oneshot = "C:/Users/Maxine/Downloads/IC/gpt4TurboOneshot"
    
    print("Extraindo métricas do dataset GPT-4-turbo...")
    metricas_sintetico = extrair_metricas_por_redacao(pasta_sintetico, is_oneshot=False)
    
    print("\nExtraindo métricas do dataset GPT-4-turbo-one-shot...")
    metricas_oneshot = extrair_metricas_por_redacao(pasta_oneshot, is_oneshot=True)
    
  
    redacoes_comuns = set(metricas_sintetico.keys()) & set(metricas_oneshot.keys())
    
    print(f"\nRedações comuns encontradas: {len(redacoes_comuns)}")
    
 
    complexidade_sintetico = []
    diversidade_sintetico = []
    complexidade_oneshot = []
    diversidade_oneshot = []
    pares_validos = []
    
    for hash_redacao in redacoes_comuns:
        complexidade_sintetico.append(metricas_sintetico[hash_redacao]['complexidade'])
        diversidade_sintetico.append(metricas_sintetico[hash_redacao]['diversidade'])
        complexidade_oneshot.append(metricas_oneshot[hash_redacao]['complexidade'])
        diversidade_oneshot.append(metricas_oneshot[hash_redacao]['diversidade'])
        pares_validos.append({
            'hash_redacao': hash_redacao,
            'titulo_sintetico': metricas_sintetico[hash_redacao]['titulo'],
            'titulo_oneshot': metricas_oneshot[hash_redacao]['titulo'],
            'sintetico': metricas_sintetico[hash_redacao],
            'oneshot': metricas_oneshot[hash_redacao]
        })
    

    pares_validos.sort(key=lambda x: x['titulo_sintetico'])
    
    resultados_comparativos = {
        'gpt4_turbo': {
            'complexidade': complexidade_sintetico,
            'diversidade': diversidade_sintetico,
            'media_complexidade': np.mean(complexidade_sintetico) if complexidade_sintetico else 0,
            'media_diversidade': np.mean(diversidade_sintetico) if diversidade_sintetico else 0,
            'count': len(complexidade_sintetico)
        },
        'gpt4_turbo_oneshot': {
            'complexidade': complexidade_oneshot,
            'diversidade': diversidade_oneshot,
            'media_complexidade': np.mean(complexidade_oneshot) if complexidade_oneshot else 0,
            'media_diversidade': np.mean(diversidade_oneshot) if diversidade_oneshot else 0,
            'count': len(complexidade_oneshot)
        },
        'pares_validos': pares_validos
    }
    
    return resultados_comparativos

def criar_boxplot_comparativo_pareado_redacao(resultados_comparativos, metric_type='complexidade'):
  
    plt.figure(figsize=(10, 6))
    
    datasets = ['GPT-4-turbo', 'GPT-4-turbo-one-shot']
    
    if metric_type == 'complexidade':
        data = [
            resultados_comparativos['gpt4_turbo']['complexidade'],
            resultados_comparativos['gpt4_turbo_oneshot']['complexidade']
        ]
        titulo = 'Comparação da Complexidade Léxica - Pares por Redação'
        ylabel = 'Índice de Complexidade Léxica'
        color_palette = ['#FF6B6B', '#4ECDC4']
    else:
        data = [
            resultados_comparativos['gpt4_turbo']['diversidade'],
            resultados_comparativos['gpt4_turbo_oneshot']['diversidade']
        ]
        titulo = 'Comparação da Diversidade Léxica - Pares por Redação'
        ylabel = 'Índice de Diversidade Léxica'
        color_palette = ['#FFA726', '#66BB6A']
    

    box_plot = plt.boxplot(data, labels=datasets, patch_artist=True, 
                          showmeans=True, meanline=True,
                          meanprops={'linestyle': '--', 'linewidth': 2.5, 'color': 'red'},
                          medianprops={'linewidth': 2, 'color': 'blue'})
    

    for patch, color in zip(box_plot['boxes'], color_palette):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    

    for i in range(len(data[0])):
        x1 = 1 + np.random.normal(0, 0.02)
        x2 = 2 + np.random.normal(0, 0.02)
        plt.plot([x1, x2], [data[0][i], data[1][i]], 'gray', alpha=0.4, linewidth=1)
        plt.scatter([x1, x2], [data[0][i], data[1][i]], color=['#FF6B6B', '#4ECDC4'], s=30, alpha=0.7)
    
    plt.title(titulo, fontsize=14, fontweight='bold', pad=20)
    plt.ylabel(ylabel, fontsize=12)
    plt.grid(axis='y', alpha=0.3)
    

    for i, dataset in enumerate(datasets):
        key = 'gpt4_turbo' if i == 0 else 'gpt4_turbo_oneshot'
        media = resultados_comparativos[key][f'media_{metric_type}']
        count = resultados_comparativos[key]['count']
        
        plt.text(i + 1, plt.ylim()[0] + 0.02, 
                f'n={count}\nμ={media:.3f}', 
                ha='center', va='bottom', fontsize=10,
                bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8))
    

    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=color_palette[0], alpha=0.7, label='GPT-4-turbo'),
        Patch(facecolor=color_palette[1], alpha=0.7, label='GPT-4-turbo-one-shot'),
        plt.Line2D([0], [0], color='red', linestyle='--', linewidth=2.5, label='Média'),
        plt.Line2D([0], [0], color='blue', linewidth=2, label='Mediana'),
        plt.Line2D([0], [0], color='gray', linewidth=1, label='Pares por redação')
    ]
    plt.legend(handles=legend_elements, loc='upper right')
    
    plt.tight_layout()
    

    output_dir = "C:/Users/Maxine/Downloads/IC/Resultados_Comparativos_Redacao"
    os.makedirs(output_dir, exist_ok=True)
    
    filename = os.path.join(output_dir, f"boxplot_pareado_redacao_{metric_type}.png")
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"Boxplot pareado por redação salvo em: {filename}")
    
    plt.show()
    return filename

def criar_boxplot_duplo_pareado_redacao(resultados_comparativos):
 
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

    data_complexidade = [
        resultados_comparativos['gpt4_turbo']['complexidade'],
        resultados_comparativos['gpt4_turbo_oneshot']['complexidade']
    ]
    
    data_diversidade = [
        resultados_comparativos['gpt4_turbo']['diversidade'],
        resultados_comparativos['gpt4_turbo_oneshot']['diversidade']
    ]
    
    datasets = ['GPT-4-turbo', 'GPT-4-turbo-one-shot']
    colors = ['#FF6B6B', '#4ECDC4']
    

    bp1 = ax1.boxplot(data_complexidade, labels=datasets, patch_artist=True,
                     showmeans=True, meanline=True,
                     meanprops={'linestyle': '--', 'linewidth': 2.5, 'color': 'red'},
                     medianprops={'linewidth': 2, 'color': 'blue'})
    
    for patch, color in zip(bp1['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    
  
    for i in range(len(data_complexidade[0])):
        x1 = 1 + np.random.normal(0, 0.02)
        x2 = 2 + np.random.normal(0, 0.02)
        ax1.plot([x1, x2], [data_complexidade[0][i], data_complexidade[1][i]], 
                'gray', alpha=0.4, linewidth=1)
    
    ax1.set_title('Complexidade Léxica - Pares por Redação', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Índice de Complexidade', fontsize=11)
    ax1.grid(axis='y', alpha=0.3)
    

    bp2 = ax2.boxplot(data_diversidade, labels=datasets, patch_artist=True,
                     showmeans=True, meanline=True,
                     meanprops={'linestyle': '--', 'linewidth': 2.5, 'color': 'red'},
                     medianprops={'linewidth': 2, 'color': 'blue'})
    
    for patch, color in zip(bp2['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    
 
    for i in range(len(data_diversidade[0])):
        x1 = 1 + np.random.normal(0, 0.02)
        x2 = 2 + np.random.normal(0, 0.02)
        ax2.plot([x1, x2], [data_diversidade[0][i], data_diversidade[1][i]], 
                'gray', alpha=0.4, linewidth=1)
    
    ax2.set_title('Diversidade Léxica - Pares por Redação', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Índice de Diversidade', fontsize=11)
    ax2.grid(axis='y', alpha=0.3)
    
 
    for i, (ax, data_comp, data_div) in enumerate(zip([ax1, ax2], data_complexidade, data_diversidade)):
        key = 'gpt4_turbo' if i == 0 else 'gpt4_turbo_oneshot'
        media_comp = resultados_comparativos[key]['media_complexidade']
        media_div = resultados_comparativos[key]['media_diversidade']
        count = resultados_comparativos[key]['count']
        
        ax.text(i + 1, ax.get_ylim()[0] + 0.02, 
                f'n={count}\nμ={media_comp:.3f}' if ax == ax1 else f'n={count}\nμ={media_div:.3f}', 
                ha='center', va='bottom', fontsize=9,
                bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8))
    
    plt.suptitle('Comparação entre GPT-4-turbo e GPT-4-turbo-one-shot (Pares por Redação)', 
                fontsize=14, fontweight='bold', y=0.98)
    plt.tight_layout()

    output_dir = "C:/Users/Maxine/Downloads/IC/Resultados_Comparativos_Redacao"
    os.makedirs(output_dir, exist_ok=True)
    
    filename = os.path.join(output_dir, "boxplot_pareado_redacao_completo.png")
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"Boxplot duplo pareado por redação salvo em: {filename}")
    
    plt.show()
    return filename

def gerar_relatorio_pareado_redacao(resultados_comparativos):
    """
    Gera relatório detalhado dos pares correspondentes por redação
    """
    output_dir = "C:/Users/Maxine/Downloads/IC/Resultados_Comparativos_Redacao"
    os.makedirs(output_dir, exist_ok=True)
    
    relatorio_path = os.path.join(output_dir, "relatorio_pareado_redacao_detalhado.txt")
    
    with open(relatorio_path, "w", encoding="utf-8") as f:
        f.write("RELATÓRIO COMPARATIVO PARES POR REDAÇÃO\n")
        f.write("=" * 60 + "\n\n")
        
        f.write(f"Total de pares válidos: {resultados_comparativos['gpt4_turbo']['count']}\n\n")
        
     
        f.write("ESTATÍSTICAS GERAIS:\n")
        f.write("-" * 30 + "\n")
        f.write("GPT-4-TURBO:\n")
        f.write(f"  Complexidade média: {resultados_comparativos['gpt4_turbo']['media_complexidade']:.4f}\n")
        f.write(f"  Diversidade média: {resultados_comparativos['gpt4_turbo']['media_diversidade']:.4f}\n\n")
        
        f.write("GPT-4-TURBO-ONE-SHOT:\n")
        f.write(f"  Complexidade média: {resultados_comparativos['gpt4_turbo_oneshot']['media_complexidade']:.4f}\n")
        f.write(f"  Diversidade média: {resultados_comparativos['gpt4_turbo_oneshot']['media_diversidade']:.4f}\n\n")
 
        diff_complexidade = (resultados_comparativos['gpt4_turbo_oneshot']['media_complexidade'] - 
                           resultados_comparativos['gpt4_turbo']['media_complexidade'])
        diff_diversidade = (resultados_comparativos['gpt4_turbo_oneshot']['media_diversidade'] - 
                          resultados_comparativos['gpt4_turbo']['media_diversidade'])
        
        f.write("DIFERENÇAS (One-shot - Standard):\n")
        f.write(f"  Complexidade: {diff_complexidade:+.4f}\n")
        f.write(f"  Diversidade: {diff_diversidade:+.4f}\n\n")
        

        f.write("DETALHES DOS PARES POR REDAÇÃO:\n")
        f.write("-" * 40 + "\n")
        
        for i, par in enumerate(resultados_comparativos['pares_validos']):
            f.write(f"\nPAR {i+1}:\n")
            f.write(f"  Título (Sintético): {par['titulo_sintetico']}\n")
            f.write(f"  Título (One-shot):  {par['titulo_oneshot']}\n")
            f.write(f"  Redação (trecho): {par['sintetico']['texto_redacao']}\n")
            f.write(f"  GPT-4-turbo: C={par['sintetico']['complexidade']:.3f}, D={par['sintetico']['diversidade']:.3f}\n")
            f.write(f"  One-shot:    C={par['oneshot']['complexidade']:.3f}, D={par['oneshot']['diversidade']:.3f}\n")
            f.write(f"  Arquivo sintético: {par['sintetico']['arquivo']}\n")
            f.write(f"  Arquivo one-shot:  {par['oneshot']['arquivo']}\n")
            f.write(f"  Comando sintético: {par['sintetico']['texto_comando']}\n")
            f.write(f"  Comando one-shot:  {par['oneshot']['texto_comando']}\n")
    
    print(f"Relatório detalhado por redação salvo em: {relatorio_path}")
    return relatorio_path

def main():
    
    print("Iniciando análise comparativa com pares por redação...")
    

    resultados_comparativos = extrair_metricas_pareadas_por_redacao()
    

    if resultados_comparativos['gpt4_turbo']['count'] == 0:
        print("Erro: Nenhum par correspondente encontrado entre os datasets.")
        return
    
    print(f"\nPares válidos encontrados: {resultados_comparativos['gpt4_turbo']['count']}")

    print("\nGerando boxplots comparativos...")
    criar_boxplot_comparativo_pareado_redacao(resultados_comparativos, 'complexidade')
    criar_boxplot_comparativo_pareado_redacao(resultados_comparativos, 'diversidade')
    criar_boxplot_duplo_pareado_redacao(resultados_comparativos)
    

    gerar_relatorio_pareado_redacao(resultados_comparativos)
    
    print("\nAnálise comparativa com pares por redação concluída!")

if __name__ == "__main__":
    main()