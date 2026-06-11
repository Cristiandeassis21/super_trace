# 🛠️ Diagnóstico de Rede Avançado (Tracert + ASN + Ping)

Uma ferramenta em Python desenvolvida para automatizar e otimizar o diagnóstico de conexões de rede em suporte técnico de telecomunicações (Provedores/ISPs). O script foi desenhado sob medida para sistemas de chamados como o **SGP**, gerando logs padronizados e totalmente em **LETRAS MAIÚSCULAS** prontas para copiar e colar.

---

## 🚀 Funcionalidades

* **Identificação de Origem Automática:** Descobre o IP público atual do cliente, ASN e nome da operadora antes de iniciar o teste.
* **Rastreamento de Rota Inteligente (Tracert IPv4):** Mapeia os saltos até o destino, consultando a geolocalização e dono do ASN de cada roteador do caminho em tempo real.
* **Teste de Estabilidade Dedicado (Ping):** Dispara 10 pacotes contínuos para o destino, coletando a latência de cada disparo e gerando o resumo de perda de pacotes e médias (mínimo, máximo e jitter).
* **Filtro de Rede Interna:** Ignora consultas de IPs privados (como `192.168.X.X` ou CGNAT) economizando tempo na execução.
* **Compatibilidade SGP:** Gera um arquivo de texto unificado (`log_chamado.txt`) padronizado em caixa alta.

---

## 📦 Pré-requisitos

O script utiliza apenas bibliotecas nativas do Python, dispensando o uso de `pip install` para dependências de código. 

A única dependência externa para gerar o executável é o **PyInstaller**:

```bash
pip install pyinstaller
```

---

## 🔧 Como Executar e Compilar

### Executando o Script via Python:

```bash
python seu_script.py
```

### Gerando o Executável (.exe) com PyInstaller:
Para gerar uma ferramenta de "dois cliques" em arquivo único para que qualquer atendente possa utilizar sem precisar ter o Python instalado na máquina:

```bash
pyinstaller --onefile seu_script.py
```

O executável final será gerado dentro da pasta `dist/`.

---

## 📝 Exemplo de Saída no Log (log_chamado.txt)
O arquivo gerado segue a seguinte estrutura:

```plaintext
============================================================
HISTORICO DE ATENDIMENTO - DIAGNOSTICO DE REDE AVANCADO
DATA/HORA DO TESTE: 11/06/2026 12:45:35
IP DE ORIGEM: 170.231.108.250
ASN DE ORIGEM: AS265053 SYS3 TELECOM
OPERADORA ORIGEM: SYS3 TELECOM
DESTINO DO TESTE: WWW.INSTAGRAM.COM
============================================================
PASSO 1: RASTREAMENTO DE ROTA (SALTOS DETALHADOS):
SALTO 01 | IP: 192.168.1.1     | ASN: N/A                  | EMPRESA: REDE INTERNA / CGNAT          | LOCAL: LOCAL
SALTO 02 | IP: 170.231.108.1   | ASN: AS265053             | EMPRESA: SYS3 TELECOM                  | LOCAL: JOAO PESSOA, BRAZIL
...
============================================================
PASSO 2: TESTE DE ESTABILIDADE E LATENCIA (PING):
DISPARANDO WWW.INSTAGRAM.COM COM 32 BYTES DE DADOS:
RESPOSTA DE 157.240.222.174: BYTES=32 TEMPO=12MS TTL=57
...
ESTATÍSTICAS DO PING:
    PACOTES: ENVIADOS = 10, RECEBIDOS = 10, PERDIDOS = 0 (0% DE PERDA),
MÍNIMO = 12MS, MÁXIMO = 13MS, MÉDIA = 12MS
============================================================
FIM DO RASTREAMENTO - INFRAESTRUTURA VERIFICADA.
============================================================
```