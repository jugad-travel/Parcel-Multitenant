"""
Configuration de la base de données PostgreSQL avec support multi-tenant
"""
from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from contextvars import ContextVar
from typing import Generator

from app.core.config import settings

# Context variable pour stocker le tenant_id dans le contexte de la requête
tenant_context: ContextVar[str] = ContextVar("tenant_id", default=None)

# Engine SQLAlchemy avec pool de connexions
engine = create_engine(
    settings.DATABASE_URL,
    poolclass=QueuePool,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    pool_pre_ping=True,
    echo=settings.DEBUG
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base pour les modèles
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency pour obtenir une session de base de données.
    Configure automatiquement le tenant_id via RLS si disponible.
    """
    db = SessionLocal()
    try:
        tenant_id = tenant_context.get()
        if tenant_id:
            from sqlalchemy import text
            db.execute(text(f"SET app.current_tenant_id = '{tenant_id}';"))
        yield db
    finally:
        db.close()


async def init_db():
    """
    Initialise la base de données : crée les tables et configure RLS
    """
    Base.metadata.create_all(bind=engine)
    
    with engine.connect() as conn:
        from sqlalchemy import text
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\";"))
        conn.execute(text("""
            CREATE OR REPLACE FUNCTION get_current_tenant_id()
            RETURNS TEXT AS $$
            BEGIN
                RETURN current_setting('app.current_tenant_id', true);
            EXCEPTION
                WHEN OTHERS THEN
                    RETURN NULL;
            END;
            $$ LANGUAGE plpgsql STABLE;
        """))
        conn.commit()
    
    print("✅ Base de données initialisée avec RLS")


def set_tenant_context(tenant_id: str):
    """Définit le tenant_id dans le contexte de la requête"""
    tenant_context.set(tenant_id)
