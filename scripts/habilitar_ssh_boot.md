# Habilitar SSH en Raspberry sin monitor

Si no puedes entrar a la Raspberry y ya tienes la microSD en tu PC:

1. Monta la particion `boot` de la microSD.
2. Crea un archivo vacio llamado `ssh` (sin extension) en la raiz de `boot`.
3. Vuelve a insertar la microSD en la Raspberry y enciendela.
4. Conecta Raspberry y PC al mismo router.
5. Busca la IP desde el router o con `hostname -I` cuando tengas acceso.

Con eso podras subir el proyecto con `scripts/subir_raspberry.ps1`.
