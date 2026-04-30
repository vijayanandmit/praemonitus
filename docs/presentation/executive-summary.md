# Praemonitus Executive Summary

## What Praemonitus Is

Praemonitus is a concept for improving asset-health visibility in electrical infrastructure by using Partial Discharge data to identify degradation risk earlier and more consistently.

In simple terms, the goal is to turn PD detections into an explainable health view for assets such as transformers, switchgear, breakers, bushings, and cables.

## What This Repository Delivers Today

This repository is the first implementation milestone. It does not yet deliver a production AI product. It delivers the foundation required to build one responsibly:

- a clear definition of the core workflow
- normalized data contracts
- a testable proof-of-concept pipeline
- deterministic health scoring logic
- acceptance tests and technical documentation

## What the Current Proof of Concept Does

The current PoC performs four core steps:

1. maps a PD event to one or more candidate assets
2. builds a PD profile for the asset
3. estimates a degradation state
4. produces a health index and risk level

The current version is intentionally deterministic and explainable. It shows how the system should behave before more advanced machine-learning models are introduced.

## Why This Matters

The source materials made the business intent clear, but left important delivery questions unresolved:

- how PD data links to real assets
- what the required input fields are
- how confidence should be represented
- when predictive outputs are justified and when they should be withheld

This repository reduces that ambiguity and creates a concrete baseline for future development.

## What It Does Not Yet Do

The current repository does not yet include:

- calibrated Remaining Useful Life prediction
- calibrated failure probability models
- live integration with PD systems
- production deployment infrastructure
- a user interface or dashboard

Those items require stronger historical data, validation criteria, and operational requirements than were available in the initial concept package.

## Current Value

This milestone gives the project a credible next step:

- the data model is clearer
- the workflow is explicit
- the proof of concept is executable
- the remaining risks are visible rather than hidden

That is the right point from which to begin deeper ML development, integration planning, and stakeholder validation.

## Recommended Next Phase

The next phase should focus on:

- runtime input validation
- persistent event history
- more realistic multi-event asset profiling
- reporting interfaces
- historical-label strategy for ML-based degradation and failure modelling

