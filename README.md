<!-- oobb-presentation:start -->
# Parametric 3D-printable funnels

AI-generated images and instructions. Errors possible.

## Summary

This catalogue provides printable funnels for bottles, rectangular openings and Gridfinity-compatible storage bins. It includes OpenSCAD source and STL files, with a local editor for defining new sizes. The Gridfinity versions are inspired by [Gridfinity, created by Zack Freedman](https://github.com/gridfinity/gridfinity).

This is an entirely AI-generated coding project. The generated outputs are included as a starting point for modifying the project with your own AI tools.

[![Generated views of gridfinity_1x1](parts/gridfinity_1x1/3dpr_presentation.png)](parts/gridfinity_1x1/)

## Details

The catalogue contains 25 definitions. Browse [funnels by type](navigation_oobb/), then by Gridfinity size and optional taxonomy name. Gridfinity part names include the grid size; a design's YAML record name remains stable when its dimensions change. All dimensions are in millimetres; flare is added on each side of the opening. Gridfinity flare is calculated from height for a 43° overhang from vertical, with the insert down on the build plate. The 4.75 mm insert follows the Gridfinity foot's stepped profile, with an adjustable 0.35 mm default clearance per side. Print a fit sample: the lip fit and support-free printing have not been physically verified.

Install Python dependencies, OpenSCAD and Blender, then run:

```powershell
python -m pip install -r requirements.txt
python action_make_all.py
python -m webserver.app
```

Open [the local editor](http://127.0.0.1:5701/) to create designs and edit dimensions. Generate again after edits to update the downloadable files. The editor is restricted to localhost.

The build generates production geometry, A4 SVG and PDF drawings, studio images and catalogue pages. It reuses unchanged renders. See the [build notes](presentation/README.md) for the render colour, migration and verification details.

## Parts

Choose a [Gridfinity, circular or rounded rectangular funnel](parts/). Each is a single printable part. The legacy definitions have been migrated from the previous YAML; their new standalone geometry approximates the old OOBB geometry and has not been verified as an exact match.

## Assembly

No assembly is required.
<!-- oobb-presentation:end -->
