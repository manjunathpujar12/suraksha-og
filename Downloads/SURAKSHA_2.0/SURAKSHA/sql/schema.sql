BEGIN;
CREATE SCHEMA IF NOT EXISTS suraksha;
REVOKE ALL ON SCHEMA suraksha FROM PUBLIC;
CREATE TABLE IF NOT EXISTS suraksha.questions (
 channel text NOT NULL CHECK(channel IN ('demo','published')),
 key text NOT NULL, position integer NOT NULL, definition jsonb NOT NULL,
 PRIMARY KEY(channel,key), UNIQUE(channel,position)
);
CREATE TABLE IF NOT EXISTS suraksha.schemes (
 id text PRIMARY KEY, kind text NOT NULL CHECK(kind IN ('life','accident','health'))
);
-- Immutable snapshots keep nested rule groups, ordered steps, source passages,
-- localized copy and document conditions together on the version reviewed.
CREATE TABLE IF NOT EXISTS suraksha.versions (
 scheme_id text REFERENCES suraksha.schemes, version integer NOT NULL CHECK(version>0),
 channel text NOT NULL CHECK(channel IN ('demo','published')), record jsonb NOT NULL,
 PRIMARY KEY(scheme_id,channel,version),
 CHECK(record->>'id'=scheme_id AND (record->>'version')::integer=version AND record->>'status'=channel),
 CHECK(record ?& ARRAY['name','sources','reviewed','overview','rule','documents','steps','application','premium']),
 CHECK(jsonb_array_length(record->'sources')>0 AND jsonb_array_length(record->'steps')>0)
);
CREATE TABLE IF NOT EXISTS suraksha.reviews (
 scheme_id text, channel text, version integer, reviewer text NOT NULL, reviewed date NOT NULL,
 recorded_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(scheme_id,channel,version),
 FOREIGN KEY(scheme_id,channel,version) REFERENCES suraksha.versions
);
ALTER TABLE suraksha.schemes DROP CONSTRAINT IF EXISTS schemes_kind_check;
ALTER TABLE suraksha.schemes ADD CONSTRAINT schemes_kind_check CHECK(kind IN ('life','accident','health','crop'));
DO $$
DECLARE tab text;
BEGIN
 FOREACH tab IN ARRAY ARRAY['schemes','versions','questions','reviews'] LOOP
  EXECUTE format('ALTER TABLE suraksha.%I ENABLE ROW LEVEL SECURITY',tab);
  IF EXISTS(SELECT 1 FROM pg_roles WHERE rolname='suraksha_reader') THEN
   EXECUTE format('DROP POLICY IF EXISTS catalogue_read ON suraksha.%I',tab);
   EXECUTE format('CREATE POLICY catalogue_read ON suraksha.%I FOR SELECT TO suraksha_reader USING (true)',tab);
  END IF;
 END LOOP;
END $$;
CREATE OR REPLACE VIEW suraksha.official_sources WITH (security_invoker=true) AS
 SELECT scheme_id, channel, version, record->>'reviewed' AS review_date,
        source->>'id' AS evidence_id, source->>'url' AS official_url,
        source->'title' AS localized_title, source->>'passage' AS evidence_passage
 FROM suraksha.versions CROSS JOIN LATERAL jsonb_array_elements(record->'sources') source;
COMMIT;
