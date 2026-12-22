# Compiling errors

**English** · [Português](pt-BR/error_compiling.md)

The most common causes are old build files and a lack of resources on the machine that compiles.

## Clean the build files

In the ESPHome Device Builder, open the panel's three-dot menu and choose **Clean Build Files**:

![Clean Build Files](pics/esphome_dashboard_clean_build_files.png)

## Little memory on the machine that compiles

The ESPHome add-on needs about 4 GB of memory (on a Raspberry Pi, the minimum is a Pi 4 with 4 GB). A manual installation needs at
least 2 GB of memory and 500 MB of swap, or 3 GB of memory. With less, the compiler hangs.

1. Limit the build resources (it gets slower) in the customization area:

   ```yaml
   esphome:
     compile_process_limit: 1
   ```

2. Restart the whole machine (in **Settings** > **System**, **Restart system**), not just Home Assistant.
3. Temporarily stop heavy add-ons, like Studio Code Server.
4. [Clean the build files](#clean-the-build-files) and compile again.

## Compile on the computer

Install ESPHome on the computer ([instructions](https://esphome.io/guides/installing_esphome.html)) and compile from the ESPHome
dashboard or from the [command line](https://esphome.io/guides/cli.html).

> [!NOTE]
> On Windows, compiling this project may fail because of the 260-character limit on paths. Use a short folder (like `C:\esp`),
> turn on long paths in Windows or compile on Linux (WSL).
