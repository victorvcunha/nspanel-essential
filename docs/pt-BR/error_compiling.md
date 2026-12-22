# Erros de compilação

[English](../error_compiling.md) · **Português**

As causas mais comuns são arquivos de compilação antigos e falta de recursos na máquina que compila.

## Limpar os arquivos de compilação

No ESPHome Device Builder, abra o menu de três pontos do painel e escolha **Clean Build Files**:

![Clean Build Files](../pics/esphome_dashboard_clean_build_files.png)

## Pouca memória na máquina que compila

O add-on do ESPHome precisa de uns 4 GB de memória (num Raspberry Pi, o mínimo é um Pi 4 com 4 GB). Uma instalação manual precisa de pelo
menos 2 GB de memória e 500 MB de swap, ou 3 GB de memória. Com menos, o compilador trava.

1. Limite os recursos da compilação (fica mais lenta) na área de personalização:

   ```yaml
   esphome:
     compile_process_limit: 1
   ```

2. Reinicie a máquina inteira (em **Configurações** > **Sistema**, **Reiniciar o sistema**), não só o Home Assistant.
3. Pare temporariamente add-ons pesados, como o Studio Code Server.
4. [Limpe os arquivos de compilação](#limpar-os-arquivos-de-compilação) e compile de novo.

## Compilar no computador

Instale o ESPHome no computador ([instruções](https://esphome.io/guides/installing_esphome.html)) e compile pelo painel do ESPHome ou
pela [linha de comando](https://esphome.io/guides/cli.html).

> [!NOTE]
> No Windows, a compilação deste projeto pode falhar pelo limite de 260 caracteres nos caminhos. Use uma pasta curta (como `C:\esp`),
> ative caminhos longos no Windows ou compile no Linux (WSL).
