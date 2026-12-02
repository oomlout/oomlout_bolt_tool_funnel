"""Project-base-style population and CAD entry point."""
def run(run_oomp_populate=True, run_scad=True, generate_stl=True, output=None, config=None, run_presentation=True, **kwargs):
    from funnel_config import load
    import working_oomp_populate
    import working_scad
    items = working_oomp_populate.main(output=output, config=config) if run_oomp_populate else (load(config) if config else load())
    if run_scad:
        working_scad.main(items=items, output=output, generate_stl=generate_stl)
    import working_svg
    working_svg.main(items=items, output=output)
    if run_presentation and run_scad and generate_stl:
        if output is not None or config is not None:
            raise ValueError('Custom output/config requires run_presentation=False')
        from presentation.build import main as build_presentation
        build_presentation(items=items)

main = run
if __name__ == '__main__': main()
