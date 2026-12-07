# Configuración única de YouTube API para operación desatendida

Para que **Biela Studio** pueda subir Shorts/devlogs, publicar comentarios iniciales y leer métricas de retención + comentarios reales de forma **100% desatendida** (siempre tras pasar el veto de `youtube-qa`), solo hay que hacer esta configuración **una única vez** (~3 minutos):

1. **Crea el canal de YouTube** con la cuenta `bielastudio5@gmail.com` en [youtube.com](https://www.youtube.com) (ej. **Biela Studio** / `@BielaStudio`).
2. Entra en [Google Cloud Console](https://console.cloud.google.com/) con `bielastudio5@gmail.com` y crea un proyecto (ej. `biela-studio-youtube`).
3. En **APIs y servicios → Biblioteca**, habilita estas dos APIs:
   - **YouTube Data API v3**
   - **YouTube Analytics API**
4. En **Pantalla de consentimiento OAuth**:
   - Tipo: **Externo**, añade `bielastudio5@gmail.com` en **Usuarios de prueba** (*Test users*).
   - Scopes necesarios:
     - `https://www.googleapis.com/auth/youtube.upload`
     - `https://www.googleapis.com/auth/youtube.force-ssl`
     - `https://www.googleapis.com/auth/yt-analytics.readonly`
5. En **Credenciales → Crear credenciales → ID de cliente de OAuth** (tipo **Aplicación de escritorio**), copia `Client ID` y `Client Secret`.
6. Obtén el `Refresh Token` una sola vez en [OAuth 2.0 Playground](https://developers.google.com/oauthplayground/) (en el engranaje superior derecho activa *"Use your own OAuth credentials"* con tu Client ID y Client Secret, selecciona los 3 scopes de arriba, autoriza con `bielastudio5@gmail.com` y pulsa *"Exchange authorization code for tokens"*).
7. Guarda las 3 variables de entorno de forma segura (mediante las tarjetas de credenciales, nunca pegadas en texto plano en el chat):
   - `YOUTUBE_CLIENT_ID`
   - `YOUTUBE_CLIENT_SECRET`
   - `YOUTUBE_REFRESH_TOKEN`

A partir de ese momento:
- `pipelines/youtube/qa_video.py` audita cada vídeo (y bloquea si hay fallos de encuadre/audio).
- `pipelines/youtube/upload_youtube.py` sube el vídeo y publica el comentario con el enlace UTM de itch.io.
- `pipelines/youtube/fetch_analytics.py` descarga vistas, retención media y comentarios reales en `reports/youtube-metrics.json` para iterar juegos y vídeos de forma autónoma.
