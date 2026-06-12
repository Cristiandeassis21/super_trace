import subprocess
import re
import urllib.request
import json
import os
import socket
import time
from datetime import datetime

def obter_comando_windows(nome_comando):
    win_dir = os.environ.get("SystemRoot", "C:\\Windows")
    caminho_native = os.path.join(win_dir, "sysnative", f"{nome_comando}.exe")
    caminho_system32 = os.path.join(win_dir, "System32", f"{nome_comando}.exe")
    return caminho_native if os.path.exists(caminho_native) else (caminho_system32 if os.path.exists(caminho_system32) else nome_comando)

def obter_dados_ip(ip=None):
    if ip and re.match(r'^(10\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[0-1])\.|100\.)', ip):
        return {"asn": "N/A", "org": "REDE INTERNA / CGNAT", "local": "LOCAL"}
    url = "http://ip-api.com/json/" if not ip else f"http://ip-api.com/json/{ip}"
    url += "?fields=status,query,as,org,city,country"
    try:
        response = urllib.request.urlopen(url, timeout=3)
        data = json.loads(response.read().decode())
        if data.get("status") == "success":
            return {"ip": data.get("query"), "asn": data.get("as", "DESCONHECIDO"), "org": data.get("org", "DESCONHECIDO"), "local": f"{data.get('city')}, {data.get('country')}"}
    except: pass
    return {"ip": ip if ip else "ERRO", "asn": "DESCONHECIDO", "org": "ERRO DE CONSULTA", "local": "DESCONHECIDO"}

def testar_porta_tcp(destino, porta=443):
    """Testa a latência abrindo uma conexão de handshake TCP direto na porta."""
    try:
        ip_alvo = socket.gethostbyname(destino)
        tempos = []
        for _ in range(3):
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1.0)
            inicio = time.time()
            s.connect((ip_alvo, porta))
            fim = time.time()
            s.close()
            tempos.append(int((fim - inicio) * 1000))
        return f"PORTA TCP {porta} ABERTA - LATENCIA MEDIA: {int(sum(tempos)/len(tempos))}MS"
    except:
        return f"PORTA TCP {porta} BLOQUEADA OU SEM RESPOSTA (POSSIVEL FALHA DE SERVICO)"

def testar_mtu_fragmentacao(destino):
    """Verifica se a rede está forçando a fragmentação de pacotes padrão de 1500 bytes (1472 payload)."""
    cmd_ping = obter_comando_windows("ping")
    processo = subprocess.Popen([cmd_ping, "-f", "-l", "1472", "-n", "1", destino], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, _ = processo.communicate()
    texto = out.decode("cp850", errors="ignore").lower()
    if "precisa ser fragmentado" in texto or "fragment" in texto:
        return "ALERTA: FALHA DE MTU DETECTADA! OS PACOTES DE 1500 BYTES ESTAO REQUERENDO FRAGMENTACAO NA ROTA."
    return "MTU 1500 TRAFEGANDO NORMALMENTE SEM FRAGMENTACAO."

def analisar_rota(destino, porta_escolhida):
    print("[+] INICIANDO VARREDURA AVANCADA N2...")
    origem = obter_dados_ip()
    agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    
    # Resolvendo DNS
    try:
        ip_resolvido = socket.gethostbyname(destino)
        dns_status = f"DNS RESOLVIDO COM SUCESSO: {destino} -> IP {ip_resolvido}"
    except:
        ip_resolvido = destino
        dns_status = f"FALHA NA RESOLUCAO DE DNS PARA O DOMINIO: {destino}"

    anomalias = []
    corpo_log = []
    
    # Executando Tracert
    corpo_log.append("="*60)
    corpo_log.append("PASSO 1: RASTREAMENTO DE ROTA (SALTOS DETALHADOS):")
    cmd_trace = obter_comando_windows("tracert")
    processo_trace = subprocess.Popen([cmd_trace, "-d", "-4", "-h", "20", destino], stdout=subprocess.PIPE, encoding="cp850", errors="ignore")
    
    for linha in iter(processo_trace.stdout.readline, ""):
        partes = linha.strip().split()
        if partes and partes[0].isdigit():
            num_salto = partes[0].zfill(2)
            ip_match = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', linha)
            if ip_match:
                ip = ip_match.group(1)
                info = obter_dados_ip(ip)
                log_linha = f"SALTO {num_salto} | IP: {ip:<15} | ASN: {info['asn']:<20} | EMPRESA: {info['org']:<30}"
            else:
                log_linha = f"SALTO {num_salto} | * * * (TIMEOUT / FIREWALL NA ROTA)"
            print(log_linha.upper())
            corpo_log.append(log_linha)

    # Executando ICMP Ping de 10 pacotes
    corpo_log.append("="*60)
    corpo_log.append("PASSO 2: ESTABILIDADE ICMP (PING CONTINUO):")
    cmd_ping = obter_comando_windows("ping")
    processo_ping = subprocess.Popen([cmd_ping, "-4", "-n", "10", "-w", "1000", destino], stdout=subprocess.PIPE, encoding="cp850", errors="ignore")
    
    latencias = []
    perda_detectada = "0%"
    
    for linha in iter(processo_ping.stdout.readline, ""):
        linha_limpa = linha.strip()
        if not linha_limpa: continue
        print(linha_limpa.upper())
        corpo_log.append(linha_limpa)
        
        # Captura latências individuais para calcular o Jitter Real
        ms_match = re.search(r'(?:tempo|time)[=<](\d+)ms', linha_limpa, re.IGNORECASE)
        if ms_match:
            latencias.append(int(ms_match.group(1)))
            
        if "perda" in linha_limpa.lower() or "loss" in linha_limpa.lower():
            perda_match = re.search(r'(\d+%)', linha_limpa)
            if perda_match: perda_detectada = perda_match.group(1)

    # Cálculos Avançados N2
    jitter_texto = "JITTER ICMP: 0MS (CONEXAO EXTREMAMENTE ESTAVEL)"
    if len(latencias) > 1:
        diferencias = [abs(latencias[i+1] - latencias[i]) for i in range(len(latencias)-1)]
        jitter_medio = int(sum(diferencias) / len(diferencias))
        jitter_texto = f"JITTER MEDIO CALCULADO: {jitter_medio}MS"
        if jitter_medio > 15:
            anomalias.append(f"❌ JITTER ALTO DETECTADO ({jitter_medio}MS) - CAUSA INSTABILIDADE EM JOGOS/VOIP.")

    if perda_detectada != "0%":
        anomalias.append(f"❌ PERDA DE PACOTES DETECTADA: {perda_detectada} DE PERDA NO DESTINO.")

    # Executando testes extras
    status_tcp = testar_porta_tcp(ip_resolvido, porta_escolhida)
    status_mtu = testar_mtu_fragmentacao(ip_resolvido)
    
    if "BLOQUEADA" in status_tcp:
        anomalias.append(f"❌ PORTA TCP {porta_escolhida} NAO RESPONDEU. O SERVICO PODE ESTAR FORA OU BLOQUEADO.")
    if "ALERTA" in status_mtu:
        anomalias.append("❌ PROBLEMA DE FRAGMENTACAO DE MTU NA ROTA.")

    # Montagem do Arquivo Final com o Bloco Isolado de Problemas
    relatorio_completo = []
    relatorio_completo.append("="*60)
    relatorio_completo.append("HISTORICO DE ATENDIMENTO - DIAGNOSTICO DE REDE AVANCADO N2")
    relatorio_completo.append(f"DATA/HORA DO TESTE: {agora}")
    relatorio_completo.append(f"IP ORIGEM: {origem['ip']} | ASN: {origem['asn']} | OPERADORA: {origem['org']}")
    relatorio_completo.append(f"DESTINO: {destino.upper()} | {dns_status.upper()}")
    relatorio_completo.append("="*60)
    relatorio_completo.append("⚠️ [COPIE APENAS ESTE BLOCO SE QUISER POSTAR SOMENTE O PROBLEMA] ⚠️")
    relatorio_completo.append("RESUMO EXCLUSIVO DA ANOMALIA DETECTADA:")
    
    if anomalias:
        for a in anomalias: relatorio_completo.append(a)
    else:
        relatorio_completo.append("✅ NENHUMA ANOMALIA DETECTADA. INFRAESTRUTURA DE TRANSPORTE 100% OK.")
        
    relatorio_completo.append(f"METRICAS EXTRAS: {status_tcp} | {status_mtu} | {jitter_texto}")
    relatorio_completo.append("="*60)
    
    # Junta com o resto dos saltos e pings detalhados
    texto_final = "\n".join(relatorio_completo + corpo_log).upper()
    
    with open("log_chamado.txt", "w", encoding="utf-8") as arquivo:
        arquivo.write(texto_final)
        
    print(f"\n[+] PROCESSO CONCLUIDO! VERIFIQUE O LOG_CHAMADO.TXT")

if __name__ == "__main__":
    alvo = input("Digite o dominio/IP de teste: ").strip()
    porta = input("Digite uma porta TCP para testar (Ex: 443, 80, 3074): ").strip()
    porta = int(porta) if porta.isdigit() else 443
    if alvo:
        alvo = re.sub(r'https?://', '', alvo).split('/')[0]
        analisar_rota(alvo, porta)