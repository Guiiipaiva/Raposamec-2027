# Arquitetura do projeto

- `raspberry/visao/`: captura e interpretação das imagens.
- `raspberry/comunicacao/`: troca de dados com o SPIKE (protocolo ainda a validar).
- `spike/`: controle dos motores, PID e máquina de estados em Pybricks.
- `testes/`: testes isolados dos módulos.

O arquivo `detector_linha.py` na raiz será mantido por enquanto. Depois vamos migrar suas partes aos poucos, testando cada etapa antes de remover qualquer código antigo.
