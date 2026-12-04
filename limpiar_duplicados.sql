-- =====================================================================
-- TautiAstra · Limpieza de cartas repetidas (correr una sola vez)
-- Supabase → SQL Editor → New query → pega esto → Run.
-- Deja la primera carta de cada persona (mismo nombre, fecha, hora y lugar)
-- y borra las copias que quedaron por calcular varias veces.
-- =====================================================================
delete from public.cartas_calculadas c
using public.cartas_calculadas o
where o.id < c.id
  and lower(coalesce(o.nombre, '')) = lower(coalesce(c.nombre, ''))
  and o.fecha_nacimiento = c.fecha_nacimiento
  and o.hora_nacimiento  = c.hora_nacimiento
  and round(o.lat::numeric, 3) = round(c.lat::numeric, 3)
  and round(o.lng::numeric, 3) = round(c.lng::numeric, 3);

-- Registros con fecha sospechosa (día 15) guardados antes del arreglo del
-- selector de fecha (4 dic 2026). El día real no se puede recuperar: la app
-- guardó 15 en vez del día que la persona eligió. Míralos con esta consulta:
-- select id, creado_en, nombre, fecha_nacimiento from public.cartas_calculadas
--  where extract(day from fecha_nacimiento) = 15 order by creado_en;
-- select correo, nombre, fecha_nacimiento from public.suscriptores
--  where extract(day from fecha_nacimiento) = 15;
