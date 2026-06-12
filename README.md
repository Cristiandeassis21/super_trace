# 🛠️ Diagnóstico de Rede Avançado N2 (Tracert + DNS + Jitter + MTU + TCP)

Uma ferramenta profissional em Python desenvolvida para automatizar, aprofundar e otimizar o diagnóstico de conexões de rede em suporte técnico de telecomunicações de nível avançado (N2/Engenharia). O script coleta métricas críticas de transporte e entrega um bloco exclusivo com o resumo de problemas estruturado em **LETRAS MAIÚSCULAS**, ideal para triagem rápida e documentação direta em sistemas de chamados (como o **SGP**).

---

## 🚀 Novas Funcionalidades Avançadas (Versão N2)

* **Resumo de Anomalias Isolado:** Uma seção inteligente no topo do log que exibe apenas as falhas detectadas (perdas, jitter alto, bloqueios). Perfeito para copiar apenas o problema e colar no chamado.
* **Identificação de Origem Automática:** Descobre o IP público atual do operador/cliente, ASN e operadora antes de iniciar os testes.
* **Rastreamento de Rota Inteligente (Tracert IPv4):** Mapeia os saltos até o destino, informando o ASN e a empresa dona de cada roteador no caminho.
* **Cálculo de Jitter Real:** Avalia a variação estatística milissegundo por milissegundo entre os 10 pacotes ICMP enviados, alertando instabilidades severas para jogos e VoIP.
* **Teste de Portas TCP (TCP Ping):** Contorna bloqueios de ping tradicional (ICMP) testando diretamente o handshake TCP na porta do serviço (ex: 80, 443, ou portas de jogos).
* **Auditoria de Fragmentação (MTU):** Dispara testes com pacotes cheios e trava de não-fragmentação para diagnosticar problemas de MTU incorreto ou overhead na rede.

---

## 📦 Pré-requisitos

O script utiliza apenas bibliotecas nativas do Python, dispensando o uso de `pip install` para o funcionamento do código.

A única dependência externa necessária para compilar e gerar o executável autônomo é o **PyInstaller**:
```bash
pip install pyinstaller
```

---

## 🔧 Como Executar e Compilar

### Executando o Script via Python:
```bash
python seu_script.py
```

### Gerando o Executável (.exe) Portátil:
Para gerar uma ferramenta de "dois cliques" em arquivo único, permitindo a execução em qualquer máquina Windows sem necessidade de instalar o Python:
```bash
pyinstaller --onefile seu_script.py
```
O executável final pronto para uso será gerado dentro da pasta `dist/`.

---

## 📝 Exemplo de Saída no Log (`log_chamado.txt`)

O relatório gerado oculta dados sensíveis e foca estritamente na análise técnica conforme o modelo abaixo:

```text
============================================================
HISTORICO DE ATENDIMENTO - DIAGNOSTICO DE REDE AVANCADO N2
DATA/HORA DO TESTE: 12/06/2026 13:45:35
IP ORIGEM: 200.X.X.X | ASN: ASXXXXX | OPERADORA: PROVEDOR_ISP
DESTINO: WWW.EXEMPLO.COM | DNS RESOLVIDO COM SUCESSO: WWW.EXEMPLO.COM -> IP 192.0.2.1
============================================================
⚠️ [COPIE APENAS ESTE BLOCO SE QUISER POSTAR SOMENTE O PROBLEMA] ⚠️
RESUMO EXCLUSIVO DA ANOMALIA DETECTADA:
❌ JITTER ALTO DETECTADO (24MS) - CAUSA INSTABILIDADE EM JOGOS/VOIP.
❌ PORTA TCP 443 NAO RESPONDEU. O SERVICO PODE ESTAR FORA OU BLOQUEADO.

METRICAS EXTRAS: PORTA TCP 443 BLOQUEADA OU SEM RESPOSTA | MTU 1500 TRFEFEGANDO NORMALMENTE SEM FRAGMENTACAO. | JITTER MEDIO CALCULADO: 24MS
============================================================
PASSO 1: RASTREAMENTO DE ROTA (SALTOS DETALHADOS):
SALTO 01 | IP: 192.168.1.1     | ASN: N/A                  | EMPRESA: REDE INTERNA / CGNAT
SALTO 02 | IP: 100.64.0.1      | ASN: N/A                  | EMPRESA: REDE INTERNA / CGNAT
SALTO 03 | IP: 200.X.X.Y       | ASN: ASXXXXX              | EMPRESA: PROVEDOR_ISP
...
============================================================
PASSO 2: ESTABILIDADE ICMP (PING CONTINUO):
DISPARANDO WWW.EXEMPLO.COM COM 32 BYTES DE DADOS:
RESPOSTA DE 192.0.2.1: BYTES=32 TEMPO=12MS TTL=56
...
ESTATÍSTICAS DO PING:
    PACOTES: ENVIADOS = 10, RECEBIDOS = 10, PERDIDOS = 0 (0% DE PERDA),
MÍNIMO = 12MS, MÁXIMO = 38MS, MÉDIA = 15MS
============================================================
```