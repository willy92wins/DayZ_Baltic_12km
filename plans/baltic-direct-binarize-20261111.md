# Sonda directa de Binarize tras excepción de AddonBuilder

La primera sonda terminó INCONCLUSIVE_PROBE_DIAGNOSTIC: 121,703 s productor,
178,406 s total, control LOG_ERROR, candidato no lanzado. Los cuatro árboles
siguen MATCH (6.893 archivos cada uno). No OPRW producido ni mapa cambiado.

Causa leída, no atribuida al terreno: AddonBuilder SHA c113de9c, constructor
BuilderConfiguration en `native-execution/addon-installed-il.txt:464-480`.
Cuando ExcludeFile no es vacío, salta la única asignación de ExcludeListFilename;
TextureHeaderBinazrizeTask lo pasa a GetFullPath (:777-779) y lanza la excepción
observada. SteamHelper.Init registra también ERROR; no se silenciará ese error.

Cambio de mecanismo explícito: invocar Binarize directamente para obtener WRP,
sin empaquetar PBO. No modifica binarios de Steam ni retoma la salida consumida.
Invocación verificada en IL `binarize-installed-il.txt:102-199`: cwd=project,
-targetBonesInterval=56, -always, -silent, -addon=project, -exclude=archivo,
-textures=temp, -binpath=directorio Binarize, source y temp/prefix. Fijar
-maxProcesses=1 para limitar consumo. Se usa la exclusión vacía preparada por
vía nativa (la ruta CLI defectuosa era la de AddonBuilder).

Contrato nuevo ligado a la misma preparación. Extracción explícita de helpers
de hashes, árboles y procesos; consumidor independiente. Nueva salida
`E:/DayZ-Baltic-Build/baltic-resume-20261111/direct-native-probe`. Igualdad de
fuente/work antes y después de cada brazo; errores/fatal nunca se filtran.
PASS exige rc0, árbol observado/pins/argv ligados, un OPRW por brazo y verificador
independiente. Sin marker de AddonBuilder porque no se ejecuta ese programa.
No acredita terreno decodificado, poses, cierre de recursos, PBO ni gameplay.

Preflight GIS fresco con una barrera de arranque de 0,5 s antes del helper
pinneado: la corrida anterior de ~0,1 s terminó antes de observar a sus dos
descendientes. No relajamos el requisito de observar los procesos; la barrera
permite observar el intérprete real antes de comenzar sus comprobaciones.

Presupuesto nuevo prospectivo: input180, preflight60, cada brazo300 con rehash
incluida y reserva1,5× lectura inicial+10; productor externo900/interno880,
observador180/interno165,total1080. RSS2GiB nativo/2,5GiB árbol global, disco2GiB.
Una review Claude<=300s, suite<=30s, una ejecución; no retries automáticos.
Un fallo nativo se conserva con su causa antes de decidir otro cambio.

## Cierre de la adversarial antes de ejecutar

SOUND-with-fixes215,922s;9testsPASS0,290s tras integración. Fuente real de ambos
brazos:30575a4400010000. Guardas exigen0WZD y salida de SHA distinto. Snapshot
antes/después del directorio binario+profile_roots configurados; no es vigilancia
global del host. Todos los archivos del perfil privado entran al escaneo de
logs, que reconoceUTF16/NUL y nunca filtraERROR. Entorno y raw_command registrados.

Desviaciones explícitas del IL: SourceDir=work/arm/root/prefix; IL usaría su
exclude.lst, aquí se fija el archivo vacío preparado; ProcessorCount se limita
a1; NoLogs no se activa y AppId se omite (el argv anterior no lo especificaba).
Popen usa cadena nativa con valores entrecomillados, shell=False; psutil/consumidor
siguen contrastando la lista argv. Artefactos sólo compilados, no aceptación.
