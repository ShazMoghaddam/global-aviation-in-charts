"""Findings: the numbers behind each chapter of the report, and the text that explains them.

Each chapter module has a ``build()`` that returns a :class:`~aviation.findings.core.Chapter`:
tables for the charts, facts for the text, and claims that the text makes about the data.
``python findings/build.py`` writes the tables and fills the chapter templates with the facts.
It stops if any claim is false, so the text can never drift away from the data.
"""
