# HEICAPNG 1.0.1

- Nueva paleta de BinniGuia, icono actualizado y colores de éxito, advertencia y error en el resumen.
- Conversión con compresión PNG 3 y hasta dos trabajadores simultáneos, con un hilo de decodificación HEIC por imagen.
- Uso de un solo trabajador cuando se detecta un único procesador lógico o no se puede determinar la cantidad.
- Se conservan la resolución y los píxeles respecto a la conversión anterior; los PNG pueden ocupar más espacio.
- Se mantienen las opciones de sobrescribir, crear nombre único o saltar, y el manejo de archivos fallidos.

HEICAPNG convierte imágenes HEIC a PNG localmente, conservando los originales.

- Plataforma objetivo: Windows 10 y 11 de 64 bits.
- Descarga el ZIP portable, extráelo y abre `HEICAPNG.exe`.
- No requiere instalar Python.
- Incluye selección recursiva de carpeta, resolución de conflictos y resumen de errores y omisiones.
- La aplicación no tiene firma digital. Windows puede mostrar advertencias de editor o reputación.
- `SHA256SUMS.txt` permite comprobar la integridad del ZIP descargado.

Consulta el README y los archivos de licencia incluidos. 
La generación automática de este paquete no certifica compatibilidad 
con todas las instalaciones de Windows ni ausencia de malware (Pero 
no esta hecho con malware te lo juro por Dieguito Maradona.

