# Copyright (c) 2026 Ibrahim OLAOYE. Tous droits réservés.
# Projet : Pôles Pilot — Plateforme territoriale et prédictive.
# Auteur : Ibrahim OLAOYE — Ingénieur Statisticien-Économètre | Data Scientist | Specialiste MEAL
# Contact : ibolaoye93@gmail.com | +229 0196958344

from sqlalchemy import String, Integer, Numeric, ForeignKey, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

class Pole(Base):
    __tablename__ = "pole"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(10), unique=True)
    nom: Mapped[str] = mapped_column(String(100))
    departements: Mapped[str] = mapped_column(Text, nullable=True)
    delegue_nom: Mapped[str] = mapped_column(String(150), nullable=True)
    communes: Mapped[list["Commune"]] = relationship(back_populates="pole")

class Commune(Base):
    __tablename__ = "commune"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True)
    nom: Mapped[str] = mapped_column(String(100))
    departement: Mapped[str] = mapped_column(String(50), nullable=True)
    pole_id: Mapped[int] = mapped_column(ForeignKey("pole.id"))
    pole: Mapped["Pole"] = relationship(back_populates="communes")

class Indicateur(Base):
    __tablename__ = "indicateur"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True)
    libelle: Mapped[str] = mapped_column(String(200))
    unite: Mapped[str] = mapped_column(String(30), nullable=True)
    niveau: Mapped[str] = mapped_column(String(20), nullable=True)
    famille_pag: Mapped[str] = mapped_column(String(40), nullable=True)

class Source(Base):
    __tablename__ = "source"
    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100), unique=True)
    type: Mapped[str] = mapped_column(String(30), nullable=True)

class ValeurIndicateur(Base):
    __tablename__ = "valeur_indicateur"
    id: Mapped[int] = mapped_column(primary_key=True)
    indicateur_id: Mapped[int] = mapped_column(ForeignKey("indicateur.id"))
    pole_id: Mapped[int] = mapped_column(ForeignKey("pole.id"))
    commune_id: Mapped[int] = mapped_column(ForeignKey("commune.id"), nullable=True)
    annee: Mapped[int] = mapped_column(Integer)
    periode: Mapped[str] = mapped_column(String(10), nullable=True)
    valeur: Mapped[float] = mapped_column(Numeric(18, 4), nullable=True)
    statut: Mapped[str] = mapped_column(String(20), default="brouillon")