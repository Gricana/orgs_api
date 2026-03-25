# Org Directory API

REST API справочник организаций/зданий/деятельности (FastAPI + async SQLAlchemy + Alembic).

## Запуск

1. Скопируйте окружение:
   - `cp .env.example .env`

2. Поднимите:
   - `docker-compose up --build`

Swagger UI:
- http://localhost:8000/docs


## Геопоиск `radius_m`: формула

В `POST /organizations/search/geo/radius` вычисляется расстояние между точками по формуле Haversine (земной радиус `R = 6_371_000 м`):

1. Переводим широту/долготу из градусов в радианы.
2. Обозначим:
   - `dlat = lat2 - lat1`
   - `dlon = lon2 - lon1`
   - `a = sin^2(dlat/2) + cos(lat1) * cos(lat2) * sin^2(dlon/2)`
   - `c = 2 * asin(sqrt(a))`
   - `distance_m = R * c`
3. Фильтр: `distance_m <= radius_m`.

Для производительности предварительно накладывается bounding box (быстрая прямоугольная фильтрация по широте/долготе), а точная проверка выполняется только для попавших в bounding box зданий.

