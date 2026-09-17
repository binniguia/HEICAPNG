# HEICAPNG
Aplicación de Windows para convertir imágenes HEIC a PNG por lotes.
Seleccionas una carpeta y hace una copia en PNG de todos los archivos de esa carpeta, sin destruir los originales.
Desarrollada en python 3.12, ttkbootstrap para la interfaz, y Pillow/pillow-heif como motor para convertir archivos.
Las versiones de las dependencias se encuentran en `requirements.txt`.
Primera versión en desarrollo: 1.0.0. sep 2026
Plataforma objetivo: Windows 10 y Windows 11 de 64 bits.

## Qué hace
- Busca archivos `.heic` en una carpeta y sus subcarpetas.
- Convierte las imágenes a PNG sin modificar los originales.
- Conserva la estructura de subcarpetas dentro de una carpeta `PNG`.
La conversión se realiza localmente: las imágenes no se suben a internet.

## Cómo usarlo
1. Pulsa **Seleccionar carpeta**. Busca la carpeta donde tienes tus archivos .HEIC,
2. Revisa la carpeta y la cantidad de archivos HEIC encontrados.
3. Pulsa **Iniciar conversión**. La aplicación creará una subcarpeta `PNG` dentro de la carpeta seleccionada [1]
4. Si hay conflictos de destino existentes, la app preguntará si quieres sobreescribir, crear unico o saltar.
5. Al finalizar, consulta el resumen y usa **Ver en el explorador** para acceder a los resultados .
o **Nueva conversión** para regresar a la pantalla inicial.

## Licencia y marca
El software se distribuye bajo
[PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/).
Consulta el archivo [license](license).

El nombre, logotipo e identidad visual de BinniGuía tienen condiciones
separadas, descritas en [branding.md](branding.md).

## Apoya el proyecto
¿Te sirvió HEICAPNG? Invítame un taco:

[Apoyar HEICAPNG en Ko-fi](https://ko-fi.com/i/IA5P226SC1W)
