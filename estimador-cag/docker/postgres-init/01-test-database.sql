-- La base de los tests de integración (TEST_DATABASE_URL), aparte de la de desarrollo, porque los
-- tests vacían la tabla. PostgreSQL corre este script solo la primera vez, con el volumen vacío.
CREATE DATABASE estimations_test;
