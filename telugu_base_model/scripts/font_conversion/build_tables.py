"""Rebuild scripts/legacy2uni/tables/*.json.  Usage: python -I build_tables.py <padma>/src/content"""
import os, sys, runpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
runpy.run_module("legacy2uni.build_tables", run_name="__main__")
