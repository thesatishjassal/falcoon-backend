CREATE EXTENSION IF NOT EXISTS btree_gist;

CREATE TABLE users (
	id VARCHAR(40) NOT NULL,
	email VARCHAR(320) NOT NULL,
	password_hash VARCHAR(255) NOT NULL,
	role VARCHAR(20) NOT NULL,
	email_verified_at TIMESTAMP WITH TIME ZONE,
	email_verification_hash VARCHAR(64),
	email_verification_expires_at TIMESTAMP WITH TIME ZONE,
	password_reset_hash VARCHAR(64),
	password_reset_expires_at TIMESTAMP WITH TIME ZONE,
	refresh_token_hash VARCHAR(64),
	refresh_token_expires_at TIMESTAMP WITH TIME ZONE,
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_users PRIMARY KEY (id),
	CONSTRAINT ck_users_users_valid_role CHECK (role IN ('coach', 'client', 'admin'))
);

CREATE UNIQUE INDEX uq_users_email_lower ON users (lower(email));

CREATE TABLE coaches (
	id VARCHAR(40) NOT NULL,
	user_id VARCHAR(40) NOT NULL,
	slug VARCHAR(80) NOT NULL,
	name VARCHAR(160) NOT NULL,
	brand_colour VARCHAR(7) NOT NULL,
	timezone VARCHAR(80) NOT NULL,
	status VARCHAR(20) NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_coaches PRIMARY KEY (id),
	CONSTRAINT uq_coaches_user_id UNIQUE (user_id),
	CONSTRAINT fk_coaches_user_id_users FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE,
	CONSTRAINT uq_coaches_slug UNIQUE (slug)
);

CREATE TABLE ai_runs (
	id VARCHAR(40) NOT NULL,
	coach_id VARCHAR(40) NOT NULL,
	feature VARCHAR(80) NOT NULL,
	model VARCHAR(120) NOT NULL,
	tokens_in INTEGER NOT NULL,
	tokens_out INTEGER NOT NULL,
	cost NUMERIC(12, 6) NOT NULL,
	status VARCHAR(30) NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_ai_runs PRIMARY KEY (id),
	CONSTRAINT ck_ai_runs_ai_nonnegative_tokens CHECK (tokens_in >= 0 AND tokens_out >= 0),
	CONSTRAINT ck_ai_runs_ai_nonnegative_cost CHECK (cost >= 0),
	CONSTRAINT fk_ai_runs_coach_id_coaches FOREIGN KEY(coach_id) REFERENCES coaches (id) ON DELETE CASCADE
);

CREATE INDEX ix_ai_runs_coach_id ON ai_runs (coach_id);

CREATE TABLE audit_log (
	id VARCHAR(40) NOT NULL,
	coach_id VARCHAR(40) NOT NULL,
	actor VARCHAR(40) NOT NULL,
	action VARCHAR(100) NOT NULL,
	target VARCHAR(255) NOT NULL,
	details TEXT,
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_audit_log PRIMARY KEY (id),
	CONSTRAINT fk_audit_log_coach_id_coaches FOREIGN KEY(coach_id) REFERENCES coaches (id) ON DELETE CASCADE,
	CONSTRAINT fk_audit_log_actor_users FOREIGN KEY(actor) REFERENCES users (id) ON DELETE RESTRICT
);

CREATE INDEX ix_audit_log_coach_id ON audit_log (coach_id);

CREATE TABLE availability_exceptions (
	id VARCHAR(40) NOT NULL,
	coach_id VARCHAR(40) NOT NULL,
	date DATE NOT NULL,
	start_time TIME WITHOUT TIME ZONE,
	end_time TIME WITHOUT TIME ZONE,
	is_blocked BOOLEAN NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_availability_exceptions PRIMARY KEY (id),
	CONSTRAINT ck_availability_exceptions_availability_exception_time_order CHECK ((start_time IS NULL AND end_time IS NULL) OR (start_time IS NOT NULL AND end_time IS NOT NULL AND start_time < end_time)),
	CONSTRAINT uq_availability_exceptions_coach_id UNIQUE (coach_id, date, start_time, end_time),
	CONSTRAINT fk_availability_exceptions_coach_id_coaches FOREIGN KEY(coach_id) REFERENCES coaches (id) ON DELETE CASCADE
);

CREATE INDEX ix_availability_exceptions_coach_date ON availability_exceptions (coach_id, date);

CREATE TABLE availability_rules (
	id VARCHAR(40) NOT NULL,
	coach_id VARCHAR(40) NOT NULL,
	weekday INTEGER NOT NULL,
	start_time TIME WITHOUT TIME ZONE NOT NULL,
	end_time TIME WITHOUT TIME ZONE NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_availability_rules PRIMARY KEY (id),
	CONSTRAINT ck_availability_rules_availability_valid_weekday CHECK (weekday BETWEEN 0 AND 6),
	CONSTRAINT ck_availability_rules_availability_rule_time_order CHECK (start_time < end_time),
	CONSTRAINT uq_availability_rules_coach_id UNIQUE (coach_id, weekday, start_time, end_time),
	CONSTRAINT fk_availability_rules_coach_id_coaches FOREIGN KEY(coach_id) REFERENCES coaches (id) ON DELETE CASCADE
);

CREATE INDEX ix_availability_rules_coach_id ON availability_rules (coach_id);

CREATE TABLE clients (
	id VARCHAR(40) NOT NULL,
	coach_id VARCHAR(40) NOT NULL,
	user_id VARCHAR(40),
	name VARCHAR(160) NOT NULL,
	email VARCHAR(320) NOT NULL,
	phone VARCHAR(40),
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_clients PRIMARY KEY (id),
	CONSTRAINT uq_clients_coach_id UNIQUE (coach_id, id),
	CONSTRAINT fk_clients_coach_id_coaches FOREIGN KEY(coach_id) REFERENCES coaches (id) ON DELETE CASCADE,
	CONSTRAINT fk_clients_user_id_users FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE SET NULL
);

CREATE INDEX ix_clients_coach_id ON clients (coach_id);

CREATE UNIQUE INDEX uq_clients_coach_email_lower ON clients (coach_id, lower(email));

CREATE TABLE connections (
	id VARCHAR(40) NOT NULL,
	coach_id VARCHAR(40) NOT NULL,
	provider VARCHAR(40) NOT NULL,
	account_id VARCHAR(255),
	encrypted_tokens VARCHAR,
	status VARCHAR(30) NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_connections PRIMARY KEY (id),
	CONSTRAINT uq_connections_coach_id UNIQUE (coach_id, provider),
	CONSTRAINT fk_connections_coach_id_coaches FOREIGN KEY(coach_id) REFERENCES coaches (id) ON DELETE CASCADE
);

CREATE TABLE entitlements (
	id VARCHAR(40) NOT NULL,
	coach_id VARCHAR(40) NOT NULL,
	product VARCHAR(60) NOT NULL,
	active_until TIMESTAMP WITH TIME ZONE,
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_entitlements PRIMARY KEY (id),
	CONSTRAINT uq_entitlements_coach_id UNIQUE (coach_id, product),
	CONSTRAINT fk_entitlements_coach_id_coaches FOREIGN KEY(coach_id) REFERENCES coaches (id) ON DELETE CASCADE
);

CREATE TABLE notifications (
	id VARCHAR(40) NOT NULL,
	coach_id VARCHAR(40) NOT NULL,
	notification_type VARCHAR(60) NOT NULL,
	body TEXT NOT NULL,
	read_at TIMESTAMP WITH TIME ZONE,
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_notifications PRIMARY KEY (id),
	CONSTRAINT fk_notifications_coach_id_coaches FOREIGN KEY(coach_id) REFERENCES coaches (id) ON DELETE CASCADE
);

CREATE INDEX ix_notifications_coach_created ON notifications (coach_id, created_at);

CREATE TABLE outbox (
	id VARCHAR(40) NOT NULL,
	coach_id VARCHAR(40) NOT NULL,
	event_type VARCHAR(100) NOT NULL,
	payload JSONB NOT NULL,
	attempts INTEGER NOT NULL,
	available_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	sent_at TIMESTAMP WITH TIME ZONE,
	last_error TEXT,
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_outbox PRIMARY KEY (id),
	CONSTRAINT fk_outbox_coach_id_coaches FOREIGN KEY(coach_id) REFERENCES coaches (id) ON DELETE CASCADE
);

CREATE INDEX ix_outbox_pending ON outbox (sent_at, created_at);

CREATE INDEX ix_outbox_coach_id ON outbox (coach_id);

CREATE TABLE pages (
	id VARCHAR(40) NOT NULL,
	coach_id VARCHAR(40) NOT NULL,
	page_type VARCHAR(60) NOT NULL,
	content JSONB NOT NULL,
	version INTEGER NOT NULL,
	published_at TIMESTAMP WITH TIME ZONE,
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_pages PRIMARY KEY (id),
	CONSTRAINT ck_pages_page_positive_version CHECK (version > 0),
	CONSTRAINT uq_pages_coach_id UNIQUE (coach_id, page_type, version),
	CONSTRAINT fk_pages_coach_id_coaches FOREIGN KEY(coach_id) REFERENCES coaches (id) ON DELETE CASCADE
);

CREATE INDEX ix_pages_coach_id ON pages (coach_id);

CREATE TABLE sessions (
	id VARCHAR(40) NOT NULL,
	coach_id VARCHAR(40) NOT NULL,
	title VARCHAR(160) NOT NULL,
	minutes INTEGER NOT NULL,
	price_pence INTEGER NOT NULL,
	currency VARCHAR(3) NOT NULL,
	active BOOLEAN NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_sessions PRIMARY KEY (id),
	CONSTRAINT ck_sessions_session_positive_duration CHECK (minutes > 0),
	CONSTRAINT ck_sessions_session_nonnegative_price CHECK (price_pence >= 0),
	CONSTRAINT uq_sessions_coach_id UNIQUE (coach_id, id),
	CONSTRAINT fk_sessions_coach_id_coaches FOREIGN KEY(coach_id) REFERENCES coaches (id) ON DELETE CASCADE
);

CREATE INDEX ix_sessions_coach_id ON sessions (coach_id);

CREATE INDEX ix_sessions_coach_active ON sessions (coach_id, active);

CREATE TABLE webhook_events (
	id VARCHAR(40) NOT NULL,
	coach_id VARCHAR(40) NOT NULL,
	provider VARCHAR(20) NOT NULL,
	event_id VARCHAR(255) NOT NULL,
	payload JSONB NOT NULL,
	processed_at TIMESTAMP WITH TIME ZONE,
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_webhook_events PRIMARY KEY (id),
	CONSTRAINT uq_webhook_provider_event UNIQUE (provider, event_id),
	CONSTRAINT fk_webhook_events_coach_id_coaches FOREIGN KEY(coach_id) REFERENCES coaches (id) ON DELETE RESTRICT
);

CREATE INDEX ix_webhook_events_coach_id ON webhook_events (coach_id);

CREATE TABLE website_keys (
	id VARCHAR(40) NOT NULL,
	coach_id VARCHAR(40) NOT NULL,
	key_hash VARCHAR(64) NOT NULL,
	allowed_domains VARCHAR(255)[] NOT NULL,
	revoked_at TIMESTAMP WITH TIME ZONE,
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_website_keys PRIMARY KEY (id),
	CONSTRAINT fk_website_keys_coach_id_coaches FOREIGN KEY(coach_id) REFERENCES coaches (id) ON DELETE CASCADE,
	CONSTRAINT uq_website_keys_key_hash UNIQUE (key_hash)
);

CREATE INDEX ix_website_keys_coach_id ON website_keys (coach_id);

CREATE TABLE bookings (
	id VARCHAR(40) NOT NULL,
	coach_id VARCHAR(40) NOT NULL,
	client_id VARCHAR(40) NOT NULL,
	session_id VARCHAR(40) NOT NULL,
	starts_at TIMESTAMP WITH TIME ZONE NOT NULL,
	ends_at TIMESTAMP WITH TIME ZONE NOT NULL,
	status VARCHAR(20) NOT NULL,
	price_pence INTEGER NOT NULL,
	currency VARCHAR(3) NOT NULL,
	hold_expires_at TIMESTAMP WITH TIME ZONE,
	booking_token_hash VARCHAR(64),
	idempotency_key VARCHAR(128),
	meeting_url VARCHAR(2048),
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_bookings PRIMARY KEY (id),
	CONSTRAINT ck_bookings_booking_time_order CHECK (starts_at < ends_at),
	CONSTRAINT ck_bookings_booking_nonnegative_price CHECK (price_pence >= 0),
	CONSTRAINT uq_bookings_coach_idempotency UNIQUE (coach_id, idempotency_key),
	CONSTRAINT uq_bookings_coach_id UNIQUE (coach_id, id),
	CONSTRAINT fk_bookings_coach_id_clients FOREIGN KEY(coach_id, client_id) REFERENCES clients (coach_id, id) ON DELETE RESTRICT,
	CONSTRAINT fk_bookings_coach_id_sessions FOREIGN KEY(coach_id, session_id) REFERENCES sessions (coach_id, id) ON DELETE RESTRICT,
	CONSTRAINT no_double_booking EXCLUDE USING gist (coach_id WITH =, tstzrange(starts_at, ends_at, '[)') WITH &&) WHERE (status IN ('held', 'confirmed')),
	CONSTRAINT fk_bookings_coach_id_coaches FOREIGN KEY(coach_id) REFERENCES coaches (id) ON DELETE RESTRICT,
	CONSTRAINT uq_bookings_booking_token_hash UNIQUE (booking_token_hash)
);

CREATE INDEX ix_bookings_coach_starts_at ON bookings (coach_id, starts_at);

CREATE TABLE payments (
	id VARCHAR(40) NOT NULL,
	coach_id VARCHAR(40) NOT NULL,
	booking_id VARCHAR(40) NOT NULL,
	provider VARCHAR(20) NOT NULL,
	provider_ref VARCHAR(255),
	amount_pence INTEGER NOT NULL,
	currency VARCHAR(3) NOT NULL,
	status VARCHAR(20) NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
	CONSTRAINT pk_payments PRIMARY KEY (id),
	CONSTRAINT ck_payments_payment_nonnegative_amount CHECK (amount_pence >= 0),
	CONSTRAINT uq_payments_provider_ref UNIQUE (provider, provider_ref),
	CONSTRAINT fk_payments_coach_id_bookings FOREIGN KEY(coach_id, booking_id) REFERENCES bookings (coach_id, id) ON DELETE RESTRICT,
	CONSTRAINT fk_payments_coach_id_coaches FOREIGN KEY(coach_id) REFERENCES coaches (id) ON DELETE RESTRICT
);

CREATE INDEX ix_payments_coach_booking ON payments (coach_id, booking_id);

GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO falcoon_app;

ALTER TABLE users ENABLE ROW LEVEL SECURITY;

ALTER TABLE users FORCE ROW LEVEL SECURITY;

CREATE POLICY users_scope ON users FOR ALL TO falcoon_app
USING (
    id = nullif(current_setting('app.user_id', true), '')
    OR lower(email) = nullif(current_setting('app.login_email', true), '')
    OR email_verification_hash = nullif(current_setting('app.email_verification_hash', true), '')
    OR password_reset_hash = nullif(current_setting('app.password_reset_hash', true), '')
    OR current_setting('app.is_admin', true) = 'true'
)
WITH CHECK (
    id = nullif(current_setting('app.user_id', true), '')
    OR current_setting('app.registration', true) = 'on'
    OR current_setting('app.is_admin', true) = 'true'
);

ALTER TABLE coaches ENABLE ROW LEVEL SECURITY;

ALTER TABLE coaches FORCE ROW LEVEL SECURITY;

CREATE POLICY coaches_scope ON coaches FOR ALL TO falcoon_app
USING (
    id = nullif(current_setting('app.coach_id', true), '')
    OR user_id = nullif(current_setting('app.user_id', true), '')
    OR current_setting('app.is_admin', true) = 'true'
)
WITH CHECK (
    id = nullif(current_setting('app.coach_id', true), '')
    OR user_id = nullif(current_setting('app.user_id', true), '')
    OR current_setting('app.is_admin', true) = 'true'
);

DO $rls$
DECLARE table_name text;
BEGIN
    FOREACH table_name IN ARRAY ARRAY[
        'ai_runs', 'audit_log', 'availability_exceptions', 'availability_rules',
        'bookings', 'clients', 'connections', 'entitlements', 'notifications',
        'outbox', 'pages', 'payments', 'sessions', 'webhook_events'
    ] LOOP
        EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', table_name);
        EXECUTE format('ALTER TABLE %I FORCE ROW LEVEL SECURITY', table_name);
        EXECUTE format(
            $policy$
                CREATE POLICY %I ON %I FOR ALL TO falcoon_app
                USING (
                    coach_id = nullif(current_setting('app.coach_id', true), '')
                    OR current_setting('app.is_admin', true) = 'true'
                )
                WITH CHECK (
                    coach_id = nullif(current_setting('app.coach_id', true), '')
                    OR current_setting('app.is_admin', true) = 'true'
                )
            $policy$,
            table_name || '_coach_scope', table_name
        );
    END LOOP;
END;
$rls$;

ALTER TABLE website_keys ENABLE ROW LEVEL SECURITY;

ALTER TABLE website_keys FORCE ROW LEVEL SECURITY;

CREATE POLICY website_keys_scope ON website_keys FOR ALL TO falcoon_app
USING (
    coach_id = nullif(current_setting('app.coach_id', true), '')
    OR key_hash = nullif(current_setting('app.website_key_hash', true), '')
    OR current_setting('app.is_admin', true) = 'true'
)
WITH CHECK (
    coach_id = nullif(current_setting('app.coach_id', true), '')
    OR current_setting('app.is_admin', true) = 'true'
);

REVOKE UPDATE, DELETE ON audit_log FROM falcoon_app;

CREATE FUNCTION reject_audit_log_mutation() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'audit_log is append-only';
END;
$$;

CREATE TRIGGER audit_log_append_only
BEFORE UPDATE OR DELETE ON audit_log
FOR EACH ROW EXECUTE FUNCTION reject_audit_log_mutation();

GRANT USAGE ON SCHEMA public TO falcoon_worker;

GRANT SELECT, UPDATE ON outbox TO falcoon_worker;

GRANT SELECT, UPDATE ON bookings TO falcoon_worker;

CREATE POLICY outbox_worker_select ON outbox FOR SELECT TO falcoon_worker
USING (sent_at IS NULL);

CREATE POLICY outbox_worker_update ON outbox FOR UPDATE TO falcoon_worker
USING (sent_at IS NULL)
WITH CHECK (sent_at IS NULL OR sent_at IS NOT NULL);

CREATE POLICY bookings_worker_select ON bookings FOR SELECT TO falcoon_worker
USING (status = 'held' AND hold_expires_at <= now());

CREATE POLICY bookings_worker_update ON bookings FOR UPDATE TO falcoon_worker
USING (status = 'held' AND hold_expires_at <= now())
WITH CHECK (status = 'expired' AND hold_expires_at <= now());
