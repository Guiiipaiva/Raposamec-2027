# 🦊 Raposa Mecânica

<p align="center">
  <strong>Visão computacional, robótica e autonomia na Olimpíada Brasileira de Robótica.</strong>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white">
  <img alt="Raspberry Pi" src="https://img.shields.io/badge/Raspberry%20Pi-4-C51A4A?logo=raspberrypi&logoColor=white">
  <img alt="OpenCV" src="https://img.shields.io/badge/OpenCV-Visão%20Computacional-5C3EE8?logo=opencv&logoColor=white">
  <img alt="LEGO SPIKE Prime" src="https://img.shields.io/badge/LEGO-SPIKE%20Prime-yellow">
  <img alt="Pybricks" src="https://img.shields.io/badge/Firmware-Pybricks-222222">
</p>

A **Raposa Mecânica** é um projeto de robô autônomo desenvolvido para a **Olimpíada Brasileira de Robótica (OBR)**. A proposta é combinar a capacidade de processamento de um Raspberry Pi com o controle de movimento de um LEGO SPIKE Prime, usando visão computacional para interpretar o percurso e tomar decisões durante a navegação.

Este repositório reúne o código, os testes e a documentação do desenvolvimento do robô.

---

## 🎯 Objetivo

Desenvolver um robô seguidor de linha capaz de interpretar o ambiente por meio de uma câmera, acompanhar o trajeto e reconhecer elementos importantes da pista, como curvas, cruzamentos e marcadores coloridos.

Mais do que fazer o robô andar, queremos construir uma arquitetura em que cada parte tenha uma função clara e possa ser testada e aprimorada separadamente.

## 🤖 Hardware

| Componente | Função |
|---|---|
| Raspberry Pi 4 (4 GB) | Processamento da visão computacional |
| Raspberry Pi HQ Camera (IMX477) | Captura de imagens da pista |
| LEGO SPIKE Prime Hub | Controle dos motores e execução da lógica de movimento |
| Motores e estrutura LEGO | Locomoção do robô |

## 🧠 Arquitetura do sistema

A ideia é dividir o trabalho entre duas unidades:

### Raspberry Pi — visão computacional

- Capturar imagens da câmera.
- Identificar a linha preta e estimar sua posição.
- Calcular informações úteis para o controle, como o erro em relação ao centro da pista.
- Reconhecer situações especiais, como cruzamentos e marcadores verdes.
- Enviar informações ao SPIKE por um meio de comunicação que ainda será validado.

### SPIKE Prime — controle e navegação

- Controlar os motores.
- Executar o controlador PID para acompanhar a linha.
- Interpretar os dados recebidos do Raspberry Pi.
- Gerenciar estados e decisões de navegação.

**Princípio do projeto:** a câmera deve fornecer informações sobre o caminho; o SPIKE deve continuar responsável pelo controle dos motores e pelo PID. Assim, a visão não precisa determinar giros por tempos fixos.

## 📁 Organização do repositório

```text
Raposamec-2027/
├── raspberry/
│   ├── visao/
│   │   ├── __init__.py
│   │   ├── camera.py
│   │   ├── linha.py
│   │   ├── cores.py
│   │   └── geometria.py
│   ├── comunicacao/
│   └── README.md
├── spike/
│   └── main.py
├── testes/
│   └── README.md
├── docs/
│   └── arquitetura.md
├── detector_linha.py
└── README.md
```

| Diretório/arquivo | Responsabilidade |
|---|---|
| `raspberry/visao/` | Captura e processamento das imagens |
| `raspberry/comunicacao/` | Comunicação entre Raspberry Pi e SPIKE |
| `spike/` | Controle do robô com Pybricks |
| `testes/` | Testes isolados de cada funcionalidade |
| `docs/` | Documentação técnica e decisões do projeto |
| `detector_linha.py` | Protótipo inicial de visão computacional |

Os módulos estão sendo organizados gradualmente. Alguns arquivos ainda são estruturas iniciais e receberão suas implementações conforme forem desenvolvidos e testados.

## 🛠️ Tecnologias

- **Python** — linguagem principal no Raspberry Pi.
- **Picamera2** — acesso à câmera Raspberry Pi.
- **OpenCV** — processamento e análise das imagens.
- **NumPy** — operações numéricas e manipulação de matrizes.
- **Flask** — disponibilização de uma página para visualizar o vídeo da câmera.
- **Pybricks** — programação do hub LEGO SPIKE Prime.

## 🚀 Executando o protótipo de visão

No Raspberry Pi, com a câmera conectada e o ambiente configurado:

1. Clone o repositório e entre na pasta:

   ```bash
   git clone https://github.com/Guiiipaiva/Raposamec-2027.git
   cd Raposamec-2027
   ```

2. Instale as dependências pelos pacotes do sistema:

   ```bash
   sudo apt update
   sudo apt install python3-picamera2 python3-opencv python3-numpy python3-flask
   ```

3. Execute o protótipo atual:

   ```bash
   python3 detector_linha.py
   ```

4. Em um dispositivo conectado à mesma rede do Raspberry Pi, abra:

   ```text
   http://raposa-pi.local:8000
   ```

> **Atenção:** essa execução corresponde ao protótipo inicial na raiz do projeto. Os módulos dentro de `raspberry/visao/` serão implementados e integrados aos poucos.

## 📊 Desenvolvimento

O projeto está em desenvolvimento. Nosso processo é evoluir por etapas, validar cada parte no hardware real e só então integrá-la ao restante do robô.

- [x] Configurar o Raspberry Pi e reconhecer a câmera HQ.
- [x] Capturar imagens com Picamera2.
- [x] Instalar e testar OpenCV, NumPy e Flask.
- [x] Criar um protótipo de visualização de vídeo.
- [x] Iniciar a detecção da linha e a análise de regiões da imagem.
- [x] Criar a estrutura inicial dos módulos do projeto.
- [ ] Separar a captura da câmera do processamento da imagem.
- [ ] Aprimorar a detecção da linha em curvas e cruzamentos.
- [ ] Detectar marcadores coloridos de forma confiável.
- [x] Definir e testar a comunicação Raspberry Pi ↔ SPIKE.
- [x] Integrar as informações da visão ao PID executado no SPIKE.
- [ ] Testar e ajustar o robô no percurso da OBR.

## 🧪 Como trabalhamos

- Testar cada módulo separadamente antes da integração.
- Registrar decisões e alterações importantes.
- Evitar valores fixos de giro quando a decisão puder ser baseada nas informações da pista.
- Priorizar código organizado, legível e fácil de calibrar.
- Validar o comportamento no robô real, não apenas na simulação ou na imagem.

## 🏁 Sobre o projeto

A Raposa Mecânica é um projeto de aprendizado e desenvolvimento em robótica. Cada etapa — da captura da imagem ao controle dos motores — faz parte da construção de um robô mais consistente, modular e autônomo.

**Construindo, testando e evoluindo. Uma linha de cada vez. 🦊**

---

<sub>Projeto desenvolvido para a Olimpíada Brasileira de Robótica (OBR).</sub>
