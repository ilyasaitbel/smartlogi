"""Index lookup columns used for filters and referential checks."""

from alembic import op

revision = "a24b7c0d319e"
down_revision = "8e5421b58253"

INDEXES = (
    ("livreurs", ("id_zone",)),
    ("colis", ("idclientexpediteur",)),
    ("colis", ("iddestinataire",)),
    ("colis", ("idzone",)),
    ("colis", ("idlivreur", "statut")),
    ("colis", ("datecreation",)),
    ("historique_livraison", ("idcolis", "datechangement", "id")),
)


def name(table, fields):
    return "_".join(("ix", table, *fields))


def upgrade():
    for table, fields in INDEXES:
        op.create_index(name(table, fields), table, list(fields))


def downgrade():
    for table, fields in reversed(INDEXES):
        op.drop_index(name(table, fields), table_name=table)
