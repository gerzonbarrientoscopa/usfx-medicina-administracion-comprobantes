"""Static route contract checks; SQL Server is never imported or contacted."""
import ast
from pathlib import Path


BACKEND = Path(__file__).resolve().parents[1]


def _function(tree, name):
    return next(
        node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name == name
    )


def test_sql_backends_expose_concept_expiration_route_and_payload():
    for filename in ("serverSQL.py", "serverSQL2012.py"):
        source = (BACKEND / filename).read_text(encoding="utf-8")
        tree = ast.parse(source)
        assert 'fecha_caducidad: date' in source
        assert '@api.post("/conceptos-recaudacion/{tid}/caducar")' in source

        expire = ast.get_source_segment(source, _function(tree, "expire_concept"))
        assert "TipoPagoCaducidad" in expire
        assert "office_scope_sql(u, oid)" in expire
        assert "MAX(p.fecha_pago)" in expire
        assert "p.id_tipo_pago=?" in expire
        assert "FROM pago_items i" in expire
        assert "b.fecha_caducidad < latest_payment_date" in expire
        assert "UPDATE tipos_pagos SET fin=?" in expire
