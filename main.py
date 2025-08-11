# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo",
#     "nbformat==5.10.4",
#     "openai==1.99.7",
#     "pydantic==2.11.7",
# ]
# ///

import marimo

__generated_with = "0.14.16"
app = marimo.App(width="columns", layout_file="layouts/main.slides.json")


@app.cell(column=0)
def _():
    import marimo as mo
    from pydantic import BaseModel, Field, computed_field
    return BaseModel, Field, computed_field, mo


@app.cell
def _(BaseModel, Field, computed_field):
    class Flow(BaseModel):
        MLD: float = Field(gt=0, description="flow in MLD. user defined value")

        @computed_field
        @property
        def cumd(self) -> float:
            return self.MLD * 1000

        @computed_field
        @property
        def cumh(self) -> float:
            return self.cumd / 24

        @computed_field
        @property
        def cummin(self) -> float:
            return self.cumh / 60

        @computed_field
        @property
        def cums(self) -> float:
            return self.cummin / 60
    return (Flow,)


@app.cell
def _(BaseModel, Field, Flow, computed_field):
    class Inlet(BaseModel):
        flow: Flow = Field(
            description="inflow to inlet chamber. an instance of Flow class"
        )
        hrt: float = Field(
            gt=29,
            description="hydraulic retention time of inlet chamber in seconds. User defined value.",
        )
        depth: float = Field(
            gt=0.2,
            description="depth of the inlet chamber in meters. user defined value",
        )
        freeboard: float = Field(
            default=0.3,
            description="freeboard provided for inlet chamber in meters. minimum 0.3 m",
        )
        length: float = Field(
            default=1.2,
            description="length of the inlet chamber in meters. user will pick one after looking at the area required",
        )

        @computed_field
        @property
        def volume(self) -> float:
            return self.flow.cums * self.hrt

        @computed_field
        @property
        def area(self) -> float:
            return self.volume / self.depth

        @computed_field
        @property
        def width(self) -> float:
            return self.area / self.length

        def display_area_requirement(self):
            return f"The area required is {self.area:.2f} sqm"

        def update_length(self, updated_length: float) -> float:
            if (
                not isinstance(updated_length, (float, int))
                or updated_length < 0.1
            ):
                raise ValueError(
                    "Length must be a positive number greater than 0.1"
                )
            self.length = updated_length
            return self.width
    return (Inlet,)


@app.cell
def _(inlet, mo):
    def display_inlet_summary():
        inlet_iteration_1_summary = f"""####Inlet Chamber Design Summary: \n
                                        ####1. Assumed Depth = {inlet.depth:.2f} m \n
                                        ####2. Assumed Length = {inlet.length:.2f} m \n
                                        ####3. Calculated Width = {inlet.width:.2f} m \n
                                        ####4. Calculated Area = {inlet.area:.2f} m2"""
        return mo.md(inlet_iteration_1_summary)
    return (display_inlet_summary,)


@app.cell
def _(Inlet):
    def design_inlet_chamber(inlet: Inlet) -> Inlet:
        inlet.depth = float(input("Assume Depth (m): "))
        hrt_input = input(
            "\nInlet chamber is designed with 30 sec HRT. Do you want to change it? [Y/N]"
        )
        if hrt_input.lower() in ("y", "yes"):
            inlet.hrt = float(input("\n Assume HRT (sec): "))
        inlet.length = float(input("\n Assume Length (m): "))
        print(
            f"\nThe inlet chamber is {inlet.length:.2f} m L x {inlet.width:.2f} m W x {inlet.depth:.2f} m SWD \n"
        )
        return inlet
    return (design_inlet_chamber,)


@app.cell(column=1)
def _(mo):
    mo.md("""#APD IPS DESIGN TOOL""")
    return


@app.cell
def _(Flow):
    project_name = input("Enter the name of the project: ")
    flow = float(input("\nEnter the flow (MLD): "))
    inflow = Flow(MLD=flow)
    return inflow, project_name


@app.cell
def _(inflow, mo, project_name):
    flow_summary = f"""##Flow Summary for {project_name}: \n 
                        Flow in MLD = **{inflow.MLD:.2f} MLD** \n 
                        Flow in m3/d = {inflow.MLD:.2f} ML/D * 1000 m3/ML \n
                        **= {inflow.cumd:.2f} m3/d** \n 
                        Flow in m3/h = {inflow.cumd:.2f} m3/d / 24 \n
                        **= {inflow.cumh:.2f} m3/h** \n 
                        Flow in m3/min = {inflow.cumh:.2f} m3/h / 60 \n
                        = **{inflow.cummin:.2f} m3/min** \n 
                        Flow in m3/sec = {inflow.cummin:.2f} m3/min / 60 \n
                        = **{inflow.cums:.2f} m3/s** \n \n \n"""
    mo.md(flow_summary)
    return


@app.cell
def _(mo):
    inlet_introduction = f"""##1. Inlet Chamber\n
    ####Let us start with the inlet chamber. Remember, the priority is to slow down incoming flow and gain control over the approach velocity towards coarse screens. Usual detention time is 30 seconds. We want the depth of the inlet chamber to be around the length of the sides. \n
    ####Assume depth as 1.2 m and calculate the area. If the dimensions are too large, increase the depth. If the dimensions are too small, decrease the depth."""
    mo.md(inlet_introduction)
    return


@app.cell
def _(Inlet, inflow):
    inlet_depth_assumed = float(input("Assumed Depth of Inlet Chamber (m): "))
    inlet = Inlet(flow=inflow, depth=inlet_depth_assumed, hrt=30)
    return (inlet,)


@app.cell
def _(inlet, mo):
    inlet_iteration_loop_text = f"""####The inlet chamber is {inlet.length:.2f} m L x {inlet.width:.2f} m W x {inlet.depth:.2f} m SWD """
    mo.md(inlet_iteration_loop_text)
    return


@app.cell
def _(design_inlet_chamber, inlet):
    while True:
        loop = input("Would you like to edit the inlet chamber design? [Y/N]: ")
        if loop.lower() in ("n", "no"):
            break
        design_inlet_chamber(inlet)
    return


@app.cell
def _(display_inlet_summary):
    display_inlet_summary()
    return


if __name__ == "__main__":
    app.run()
