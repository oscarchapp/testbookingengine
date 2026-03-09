**Prueba de selección** 

*Buscador de reservas* 

El proyecto consiste en una aplicación Django de un motor de reservas para un hotel que ya ha  sido desarrollada y alojada en Github.  

**Enlace al repositorio**: https://github.com/oscarchapp/testbookingengine 

En el *README* del repositorio se encuentra la información para desplegar la aplicación en  local. También se incluye un backup de SQLite con la configuración inicial. 

**Descripción del proyecto actual** 

La pantalla principal de la aplicación es un listado de reservas.  

Una reserva consiste de: 

● fecha entrada 

● fecha salida 

● tipo de habitación 

● nº huéspedes 

● datos de contacto (nombre, email, teléfono) 

● precio total de la reserva 

● localizador  

● nº de habitación (opcional) 

La funcionalidad principal es la de crear una nueva reserva. En la parte superior hay un botón  de “Nueva reserva” que lleva a una pantalla que permite introducir 2 fechas (entrada y salida) y  el número de huéspedes. Al buscar entre 2 fechas se muestra la siguiente información:  ● Tipo de habitación  

● Nº de habitaciones disponibles para este rango de fechas  

● Precio total de la estancia  

● Un botón para seleccionar esa habitación 

Tras seleccionar la habitación deseada, se muestra un formulario donde se debe introducir los  datos de contacto para la reserva (nombre, email, teléfono). Al finalizar el formulario se creará  la reserva (con un localizador alfanumérico único) y se mostrará la pantalla con el listado de  reservas.  
Algunos detalles a tener en cuenta:  

● Hay 4 tipos de habitaciones: 10 individuales, 5 dobles, 4 triples, 6 cuádruples.  ● El precio diario de cada tipo de habitación es: individual=20€/día, doble=30€/día,  triple=40€/día, cuádruple=50€/día  

● En una habitación individual sólo cabe 1 persona (huésped). En una doble caben 1 o 2  personas. En una Triple caben 1, 2, o 3 personas. En una cuádruple caben 1, 2, 3 o 4  personas. Por lo tanto si el usuario hace una búsqueda para 3 personas, solo deberá  mostrar habitaciones triples y cuádruples (siempre y cuando estén disponibles para  esas fechas) . 

● A medida que se vayan creando reservas, debe descontarse del número de  habitaciones disponibles de ese tipo para ese rango de fechas. Solo se podrán crear  reservas desde la fecha actual hasta el 31/12/2026.  

**Requisitos de la prueba:** 

A continuación, se describen algunos ejercicios sobre cambios de funcionalidad en la aplicación  existente. Se requiere que el candidato cree pull-request por cada uno y se valorará la calidad  del código, buenas prácticas y la inclusión de tests.  

Cualquier cambio añadido sobre lo aquí explicado que suponga una mejora en la aplicación  será bienvenida y tenida en cuenta. 

1\. **Filtrar panel de habitaciones**: 

En la sección de Habitaciones, actualmente se muestra una lista completa de todas las  habitaciones existentes, con su nombre (ej Room 1.1).  

Se debe añadir un formulario en la parte superior para poder filtrar los resultados de la lista,  permitiendo buscar únicamente por el nombre de la habitación. Dicho filtro debe buscar  habitaciones cuyo campo “name” contenga el texto introducido en el formulario. Por ejemplo, si  se introduce “Room 1”, se mostrarán las habitaciones “Room 1.1”, “Room 1.2”, etc, pero no  otras como “Room 2.1”. 

*Nota*: se puede realizar de cualquier forma, bien por un formulario HTML que envíe un POST a  la view, con Javascript y AJAX o cualquier otra que el candidato considere mejor. El diseño de  la interfaz no es importante, puede ser un formulario básico sin estilo. 

**2\. Añadir porcentaje de ocupación** 

En la sección de Dashboard, se muestran varios “widgets” con datos de las reservas actuales.  
Se requiere añadir un nuevo widget llamado “% ocupación”, cuyo cálculo es el siguiente: *Cantidad total de reservas en estado confirmada / número de habitaciones existentes.* 

Nota: Adaptar el diseño del Dashboard para mostrar este nuevo valor en la interfaz, alineado al  resto de elementos o de la forma que considere mejor el candidato. 

**3\. Edición de reservas** 

En la pantalla principal se muestran todas las reservas realizadas y se permite actualmente  poder editar los datos de contacto. 

Se requiere añadir una nueva funcionalidad para editar las fechas de la reserva, añadiendo un  enlace a cada reserva similar al de “Editar datos de contacto”. Dicho enlace debe llevar una  nueva página con un formulario similar al de crear nueva reserva, pero solo con los campos de  fecha de entrada y salida y un botón de “Guardar”. 

Además de editar los campos de la reserva, se debe realizar la misma validación que al crear  una nueva reserva, es decir, comprobar que la habitación actual está disponible en las nuevas  fechas seleccionadas. Si existen otras reservas ocupando en las mismas fechas, se debe  mostrar un error: “No hay disponibilidad para las fechas seleccionadas”. 

**Instrucciones para la prueba técnica** 

En el repositorio mencionado encontrarás el punto de partida para la prueba donde debes crear  los pull requests. 

Tu objetivo es completar las 3 tareas que indicamos en este documento. No hay una única  forma correcta de abordarla. Nos interesa ver cómo trabajas, cómo estructuras tus cambios y  cómo los presentas al equipo. 

Piensa en esta prueba como una pequeña simulación del día a día en el trabajo. Cuando hayas terminado, recuerda indicarnos tu nombre de usuario en Github.