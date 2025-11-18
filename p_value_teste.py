
import numpy as np
import scipy.stats as stats
from scipy.stats import mannwhitneyu, t
import matplotlib.pyplot as plt
import pandas as pd
    

def calcular_intervalo_confianca(dados, confianca=0.95):
   
    if len(dados) == 0:
        return 0, 0, 0
    
    n = len(dados)
    media = np.mean(dados)
    erro_padrao = stats.sem(dados)
    

    if n <= 30:
        intervalo = erro_padrao * t.ppf((1 + confianca) / 2, n - 1)
    else:
        intervalo = erro_padrao * stats.norm.ppf((1 + confianca) / 2)
    
    limite_inferior = media - intervalo
    limite_superior = media + intervalo
    
    return media, limite_inferior, limite_superior

def teste_hipotese_complexidade(complexidade_original, complexidade_sintetica):
  
    print("=" * 70)
    print("TESTE DE HIPÓTESE - COMPLEXIDADE LÉXICA")
    print("=" * 70)
    
    media_original = np.mean(complexidade_original)
    media_sintetica = np.mean(complexidade_sintetica)
    
    print(f"Complexidade Original:  Média = {media_original:.4f}, N = {len(complexidade_original)}")
    print(f"Complexidade Sintética: Média = {media_sintetica:.4f}, N = {len(complexidade_sintetica)}")
    print(f"Diferença: {media_sintetica - media_original:.4f}")
    
 
    estatistica, p_value = mannwhitneyu(
        complexidade_sintetica, 
        complexidade_original, 
        alternative='greater'
    )
    
    print(f"\nTeste de Mann-Whitney U:")
    print(f"Estatística U = {estatistica:.4f}")
    print(f"p-value = {p_value:.4f}")
    

    alpha = 0.05
    print(f"\nNível de significância (α) = {alpha}")
    
    if p_value < alpha:
        print("DECISÃO: Rejeitamos H0")
        print("CONCLUSÃO: Há evidências estatísticas de que a complexidade léxica sintética é MAIOR que a original")
    else:
        print("DECISÃO: Não rejeitamos H0")
        print("CONCLUSÃO: Não há evidências estatísticas de que a complexidade léxica sintética seja maior que a original")
    
    return estatistica, p_value

def teste_hipotese_diversidade(diversidade_original, diversidade_sintetica):
   
   
    print("\n" + "=" * 70)
    print("TESTE DE HIPÓTESE - DIVERSIDADE LÉXICA")
    print("=" * 70)
    
    media_original = np.mean(diversidade_original)
    media_sintetica = np.mean(diversidade_sintetica)
    
    print(f"Diversidade Original:  Média = {media_original:.4f}, N = {len(diversidade_original)}")
    print(f"Diversidade Sintética: Média = {media_sintetica:.4f}, N = {len(diversidade_sintetica)}")
    print(f"Diferença: {media_sintetica - media_original:.4f}")
    

    estatistica, p_value = mannwhitneyu(
        diversidade_sintetica, 
        diversidade_original, 
        alternative='greater'
    )
    
    print(f"\nTeste de Mann-Whitney U:")
    print(f"Estatística U = {estatistica:.4f}")
    print(f"p-value = {p_value:.4f}")
    
   
    alpha = 0.05
    print(f"\nNível de significância (α) = {alpha}")
    
    if p_value < alpha:
        print("DECISÃO: Rejeitamos H0")
        print("CONCLUSÃO: Há evidências estatísticas de que a diversidade léxica sintética é MAIOR que a original")
    else:
        print("DECISÃO: Não rejeitamos H0")
        print("CONCLUSÃO: Não há evidências estatísticas de que a diversidade léxica sintética seja maior que a original")
    
    return estatistica, p_value

def calcular_intervalos_confianca_completos(complexidade_original, complexidade_sintetica, 
                                          diversidade_original, diversidade_sintetica):
    """
    Calcula intervalos de confiança de 95% para todas as métricas
    """
    print("\n" + "=" * 70)
    print("INTERVALOS DE CONFIANÇA (95%)")
    print("=" * 70)
    
 
    media_comp_orig, li_comp_orig, ls_comp_orig = calcular_intervalo_confianca(complexidade_original)
    

    media_comp_sint, li_comp_sint, ls_comp_sint = calcular_intervalo_confianca(complexidade_sintetica)
    
 
    media_div_orig, li_div_orig, ls_div_orig = calcular_intervalo_confianca(diversidade_original)
    
 
    media_div_sint, li_div_sint, ls_div_sint = calcular_intervalo_confianca(diversidade_sintetica)
    

    resultados = [
        {
            'Métrica': 'Complexidade Original',
            'Média': media_comp_orig,
            'IC Inferior': li_comp_orig,
            'IC Superior': ls_comp_orig,
            'Amplitude IC': ls_comp_orig - li_comp_orig
        },
        {
            'Métrica': 'Complexidade Sintética',
            'Média': media_comp_sint,
            'IC Inferior': li_comp_sint,
            'IC Superior': ls_comp_sint,
            'Amplitude IC': ls_comp_sint - li_comp_sint
        },
        {
            'Métrica': 'Diversidade Original',
            'Média': media_div_orig,
            'IC Inferior': li_div_orig,
            'IC Superior': ls_div_orig,
            'Amplitude IC': ls_div_orig - li_div_orig
        },
        {
            'Métrica': 'Diversidade Sintética',
            'Média': media_div_sint,
            'IC Inferior': li_div_sint,
            'IC Superior': ls_div_sint,
            'Amplitude IC': ls_div_sint - li_div_sint
        }
    ]
    
    df = pd.DataFrame(resultados)
    print(df.round(4))
    
    return resultados

def analise_estatistica_completa(complexidade_original, complexidade_sintetica,
                                diversidade_original, diversidade_sintetica):

    print("ANÁLISE ESTATÍSTICA - COMPLEXIDADE E DIVERSIDADE LÉXICA")
    print("=" * 70)
    

    if (len(complexidade_original) == 0 or len(complexidade_sintetica) == 0 or
        len(diversidade_original) == 0 or len(diversidade_sintetica) == 0):
        print("ERRO: Um ou mais grupos não possuem dados suficientes.")
        return
    

    estatistica_comp, p_value_comp = teste_hipotese_complexidade(
        complexidade_original, complexidade_sintetica
    )
    
    estatistica_div, p_value_div = teste_hipotese_diversidade(
        diversidade_original, diversidade_sintetica
    )
    

    resultados_ic = calcular_intervalos_confianca_completos(
        complexidade_original, complexidade_sintetica,
        diversidade_original, diversidade_sintetica
    )
    
    print("\n" + "=" * 70)
    print("RESUMO EXECUTIVO")
    print("=" * 70)
    
    print(f"Complexidade Léxica:")
    print(f"  p-value = {p_value_comp:.4f} | Diferença = {np.mean(complexidade_sintetica) - np.mean(complexidade_original):.4f}")
    
    print(f"Diversidade Léxica:")
    print(f"  p-value = {p_value_div:.4f} | Diferença = {np.mean(diversidade_sintetica) - np.mean(diversidade_original):.4f}")
    
  
    alpha = 0.05
    print(f"\nINTERPRETAÇÃO GERAL (α = {alpha}):")
    
    if p_value_comp < alpha:
        print("✓ Complexidade sintética é SIGNIFICATIVAMENTE maior que a original")
    else:
        print("✗ Complexidade sintética NÃO é significativamente maior que a original")
    
    if p_value_div < alpha:
        print("✓ Diversidade sintética é SIGNIFICATIVAMENTE maior que a original")
    else:
        print("✗ Diversidade sintética NÃO é significativamente maior que a original")
    
    return {
        'p_value_complexidade': p_value_comp,
        'p_value_diversidade': p_value_div,
        'estatistica_complexidade': estatistica_comp,
        'estatistica_diversidade': estatistica_div,
        'intervalos_confianca': resultados_ic
    }

def main():
 
    print("ANÁLISE ESTATÍSTICA DOS DADOS DE COMPLEXIDADE E DIVERSIDADE LÉXICA")
    print("=" * 70)
    

    complexidade_original = [5.1, 5.2, 5.0, 5.3, 5.1, 5.4, 5.2, 5.1, 5.3, 5.0]
    complexidade_sintetica = [5.5, 5.6, 5.4, 5.7, 5.5, 5.8, 5.6, 5.5, 5.7, 5.4]
    
    diversidade_original = [0.72, 0.74, 0.71, 0.73, 0.75, 0.72, 0.74, 0.73, 0.72, 0.74]
    diversidade_sintetica = [0.68, 0.67, 0.69, 0.66, 0.68, 0.67, 0.69, 0.68, 0.67, 0.66]
    

    resultados = analise_estatistica_completa(
        complexidade_original, complexidade_sintetica,
        diversidade_original, diversidade_sintetica
    )
    
    return resultados

if __name__ == "__main__":
    main()