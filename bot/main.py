
name: Comprobar billetes ALSA

on:
  schedule:
    # Cada 15 minutos
    - cron: "*/15 * * * *"

  workflow_dispatch:
    inputs:
      accion:
        description: "Qué quieres ejecutar"
        required: true
        type: choice
        options:
          - comprobar
          - prueba-notificaciones
        default: comprobar

# Nunca dos comprobaciones a la vez
concurrency:
  group: alsa-check
  cancel-in-progress: false

permissions:
  contents: read

jobs:
  check:
    runs-on: ubuntu-latest
    timeout-minutes: 12

    steps:
      - name: Descargar el código
        uses: actions/checkout@v4

      - name: Instalar Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip

      - name: Instalar dependencias
        run: pip install -r requirements.txt

      - name: Caché del navegador Playwright
        uses: actions/cache@v4
        with:
          path: ~/.cache/ms-playwright
          key: playwright-${{ runner.os }}-${{ hashFiles('requirements.txt') }}

      - name: Instalar Chromium
        run: python -m playwright install --with-deps chromium

      - name: Recuperar estado anterior
        uses: actions/cache/restore@v4
        with:
          path: state
          key: alsa-state-${{ github.run_id }}
          restore-keys: alsa-state-

      - name: Comprobar disponibilidad o probar correo
        env:
          GMAIL_USER: ${{ secrets.GMAIL_USER }}
          GMAIL_APP_PASSWORD: ${{ secrets.GMAIL_APP_PASSWORD }}
          EMAIL_TO: ${{ secrets.EMAIL_TO }}
          CALLMEBOT_PHONE: ${{ secrets.CALLMEBOT_PHONE }}
          CALLMEBOT_APIKEY: ${{ secrets.CALLMEBOT_APIKEY }}
        run: |
          if [ "${{ inputs.accion }}" = "prueba-notificaciones" ]; then
            python -m bot.main --test-notify
          else
            python -m bot.main
          fi

      - name: Guardar estado
        if: always()
        uses: actions/cache/save@v4
        with:
          path: state
          key: alsa-state-${{ github.run_id }}-${{ github.run_attempt }}



if __name__ == "__main__":
    sys.exit(main())
