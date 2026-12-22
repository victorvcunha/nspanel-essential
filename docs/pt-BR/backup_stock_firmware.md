# Backup do firmware original

[English](../backup_stock_firmware.md) · **Português**

Passo opcional: guardar uma cópia do firmware original da Sonoff do ESP32 do painel antes da primeira gravação.
Com ela, dá para voltar o painel ao estado de fábrica (para testar um defeito com o software da Sonoff, usar a garantia, vender ou doar).

## Por que fazer

Cada painel sai de fábrica com credenciais próprias gravadas no ESP32, que a nuvem eWeLink usa para identificá-lo.
A primeira gravação apaga essas credenciais para sempre. Cópias do firmware original encontradas na internet têm as credenciais de outro
painel, e o app eWeLink recusa o aparelho.

> [!IMPORTANT]
> O backup só é possível **antes** da primeira gravação. Com mais de um painel, faça um backup de cada e identifique bem
> (por exemplo `nspanel_sala_original.bin`): cada backup só serve no painel de onde saiu.

## O que entra

O backup cobre o ESP32. A memória da tela Nextion não pode ser lida, então o `.tft` original da Sonoff não entra; para restaurar tudo, é
preciso também o `.tft` original, que este projeto não distribui.

> [!CAUTION]
> O arquivo tem as credenciais do painel e pode ter o nome e a senha do seu Wi-Fi. Guarde bem e **nunca compartilhe**, nem em issues do GitHub.

## Fazer o backup

Use a mesma ligação pelo adaptador USB-serial da primeira gravação, com `IO0` no `GND` (veja [Instalação](install.md#2-primeira-gravação-pelo-cabo)).

1. Instale o `esptool` (precisa do [Python](https://www.python.org/downloads/)):

   ```bash
   pip install esptool
   ```

2. Descubra a porta serial do adaptador (por exemplo `COM3` no Windows ou `/dev/ttyUSB0` no Linux).
3. Leia a flash inteira (4 MB):

   ```bash
   esptool --port <PORTA> --baud 115200 read-flash 0 0x400000 nspanel_original.bin
   ```

4. Confira o backup:

   ```bash
   esptool --port <PORTA> --baud 115200 verify-flash 0 nspanel_original.bin
   ```

   Só continue se a conferência der certo.

Feche o terminal para liberar a porta e siga com a gravação do firmware.

## Restaurar

1. **Tela:** com o NSPanel Essential ainda rodando, ponha o `.tft` original num servidor local e mande com a ação
   [`upload_tft`](api.md#gravar-um-tft-upload_tft) (ligue antes `include_action_upload_tft: true`).
   Depois disso a tela não responde mais ao firmware; é esperado.
2. **ESP32:** abra o painel, ligue como na primeira gravação e grave o backup **deste** painel:

   ```bash
   esptool --port <PORTA> --baud 115200 write-flash 0 nspanel_original.bin
   ```

3. Monte e ligue. O painel volta com a interface da Sonoff e pode ser pareado no eWeLink.

Sem backup, o painel não volta totalmente ao original; ainda dá para gravar só o `.tft` original, para comparar.
