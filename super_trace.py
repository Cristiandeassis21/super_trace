import subprocess
import re
import urllib.request
import json
import os
from datetime import datetime

def obter_comando_windows(nome_comando):
    """Garante o caminho correto do executável no Windows (evita falhas de redirecionamento x64)."""
    win_dir = os.environ.get("SystemRoot", "C:\\Windows")
    caminho_native = os.path.join(win_dir, "sysnative", f"{nome_comando}.exe")
    caminho_system32 = os.path.join(win_dir, "System32", f"{nome_comando}.exe")
    
    if os.path.exists(caminho_native):
        return caminho_native
    if os.path.exists(caminho_system32):
        return caminho_system32
    return nome_comando

def obter_dados_ip(ip=None):
    """Consulta dados públicos do IP (ASN, Operadora, Cidade)."""
    if ip and re.match(r'^(10\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[0-1])\.|100\.)', ip):
        return {"asn": "N/A", "org": "REDE INTERNA / CGNAT", "local": "LOCAL"}
    
    url = "http://ip-api.com/json/" if not ip else f"http://ip-api.com/json/{ip}"
    url += "?fields=status,query,as,org,city,country"
    
    try:
        response = urllib.request.urlopen(url, timeout=3)
        data = json.loads(response.read().decode())
        if data.get("status") == "success":
            return {
                "ip": data.get("query"),
                "asn": data.get("as", "DESCONHECIDO"),
                "org": data.get("org", "DESCONHECIDO"),
                "local": f"{data.get('city')}, {data.get('country')}"
            }
    except:
        pass
    return {"ip": ip if ip else "ERRO", "asn": "DESCONHECIDO", "org": "ERRO DE CONSULTA", "local": "DESCONHECIDO"}

def analisar_rota(destino):
    print("[+] COLETANDO INFORMAÇÕES DA SUA REDE DE ORIGEM...")
    origem = obter_dados_ip()
    agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    
    linhas_relatorio = []
    
    # Montando e exibindo o Cabeçalho
    linhas_relatorio.append("="*60)
    linhas_relatorio.append("HISTORICO DE ATENDIMENTO - DIAGNOSTICO DE REDE AVANCADO")
    linhas_relatorio.append(f"DATA/HORA DO TESTE: {agora}")
    linhas_relatorio.append(f"IP DE ORIGEM: {origem['ip']}")
    linhas_relatorio.append(f"ASN DE ORIGEM: {origem['asn']}")
    linhas_relatorio.append(f"OPERADORA ORIGEM: {origem['org']}")
    linhas_relatorio.append(f"DESTINO DO TESTE: {destino}")
    linhas_relatorio.append("="*60)
    linhas_relatorio.append("PASSO 1: RASTREAMENTO DE ROTA (SALTOS DETALHADOS):")
    
    # Imprime o cabeçalho inicial na tela do terminal
    for l in linhas_relatorio:
        print(l.upper())
        
    print(f"\n[+] INICIANDO TRACERT PARA {destino}... MOSTRANDO SALTOS ABAIXO:\n")
    
    cmd_trace = obter_comando_windows("tracert")
    
    # O parâmetro "-4" força o Windows a usar IPv4 para não ignorar os saltos
    processo_trace = subprocess.Popen(
        [cmd_trace, "-d", "-4", "-h", "30", destino], 
        stdout=subprocess.PIPE, 
        stderr=subprocess.PIPE,
        encoding="cp850",
        errors="ignore"
    )
    
    # Lendo o Tracert linha por linha em tempo real
    for linha in iter(processo_trace.stdout.readline, ""):
        linha_limpa = linha.strip()
        partes = linha_limpa.split()
        
        if partes and partes[0].isdigit():
            num_salto = partes[0].zfill(2)
            ip_match = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', linha_limpa)
            
            if ip_match:
                ip = ip_match.group(1)
                info = obter_dados_ip(ip)
                log_linha = f"SALTO {num_salto} | IP: {ip:<15} | ASN: {info['asn']:<20} | EMPRESA: {info['org']:<30} | LOCAL: {info['local']}"
            elif "*" in linha_limpa:
                log_linha = f"SALTO {num_salto} | * * * (TIMEOUT / FIREWALL OCULTANDO O IP DO ROTEADOR)"
            else:
                continue
                
            print(log_linha.upper())
            linhas_relatorio.append(log_linha)
            
    # Finalizando o Passo 1
    linhas_relatorio.append("="*60)
    linhas_relatorio.append("PASSO 2: TESTE DE ESTABILIDADE E LATENCIA (PING):")
    print("\n" + "=".center(60, "="))
    print("PASSO 2: TESTE DE ESTABILIDADE E LATENCIA (PING):")
    print("=".center(60, "=") + "\n")
    
    cmd_ping = obter_comando_windows("ping")
    
    # Dispara o ping com "-4" (IPv4) e traz todos os 10 pacotes na tela
    processo_ping = subprocess.Popen(
        [cmd_ping, "-4", "-n", "10", "-w", "1000", destino],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        encoding="cp850",
        errors="ignore"
    )
    
    # Lendo e imprimindo o teste de ping (disparos 1 a 10 + estatísticas)
    for linha in iter(processo_ping.stdout.readline, ""):
        linha_limpa = linha.strip()
        if linha_limpa:
            print(linha_limpa.upper())
            linhas_relatorio.append(linha_limpa)
            
    linhas_relatorio.append("="*60)
    linhas_relatorio.append("FIM DO RASTREAMENTO - INFRAESTRUTURA VERIFICADA.")
    linhas_relatorio.append("="*60)
    
    print("\n" + "="*60)
    print("FIM DO RASTREAMENTO - INFRAESTRUTURA VERIFICADA.")
    print("="*60)
    
    # Converte a lista inteira do log para letras MAIÚSCULAS
    texto_final = "\n".join(linhas_relatorio).upper()
    
    # Grava o log formatado no arquivo de texto
    nome_arquivo = "log_chamado.txt"
    with open(nome_arquivo, "w", encoding="utf-8") as arquivo:
        arquivo.write(texto_final)
        
    print(f"\n[+] SUCESSO! LOG FORMATADO SALVO EM: {nome_arquivo}")
    print("[+] TUDO EM MAIÚSCULAS. PRONTO PARA COPIAR E COLAR NO SGP!")

if __name__ == "__main__":
    alvo = input("Digite o dominio/IP do jogo ou servico (ex: br.valve.net): ").strip()
    if alvo:
        # Limpeza preventiva caso colem links de sites (http/https)
        alvo = re.sub(r'https?://', '', alvo).split('/')[0]
        analisar_rota(alvo)