
import streamlit as st
import pandas as pd
import numpy as np
import random
import plotly.express as px

from integrated_factory import IntegratedFactory
from optimisation import ProductionOptimiser

from reports import EngineeringReport


# PAGE CONFIGURATION

st.set_page_config(
    page_title="ForgeIQ",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)


# CUSTOM STYLING

st.markdown(
    """
    <style>

    .stApp {
        background-color: #0e1117;
    }

    [data-testid="stMetric"] {
        background-color: #161b22;
        border: 1px solid #30363d;
        padding: 18px;
        border-radius: 10px;
    }

    [data-testid="stMetricValue"] {
        color: #58a6ff;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# APPLICATION HEADER

st.title("🏭 ForgeIQ")

st.subheader(
    "Intelligent Manufacturing & Industrial Optimisation"
)

st.caption(
    "Industrial Digital Twin | Manufacturing Engineering "
    "| Industry 4.0"
)

st.divider()


# SIDEBAR CONFIGURATION

with st.sidebar:

    st.header("Factory Configuration")

    duration = st.slider(
        "Simulation duration (hours)",
        min_value=1,
        max_value=48,
        value=8
    )

    arrival_interval = st.slider(
        "Component arrival interval (min)",
        min_value=0.5,
        max_value=10.0,
        value=2.5,
        step=0.5
    )

    initial_health = st.slider(
        "Initial equipment health (%)",
        min_value=10,
        max_value=100,
        value=100
    )

    auto_maintenance = st.toggle(
        "Automatic maintenance",
        value=True
    )

    seed = st.number_input(
        "Random seed",
        min_value=0,
        max_value=100000,
        value=42
    )

    run_simulation = st.button(
        "Run Factory Simulation",
        type="primary",
        use_container_width=True
    )

    st.divider()

    st.caption("ForgeIQ v1.0")

    st.caption(
        "Manufacturing Engineering Portfolio Project"
    )


# SESSION STATE

if "factory" not in st.session_state:

    st.session_state.factory = None


# SIMULATION EXECUTION

if run_simulation:

    with st.spinner("Running factory simulation..."):

        random.seed(int(seed))
        np.random.seed(int(seed))

        factory = IntegratedFactory(
            arrival_interval=arrival_interval,
            auto_maintenance=auto_maintenance,
            initial_health=initial_health
        )

        factory.run(
            duration=duration * 60
        )

        st.session_state.factory = factory


# INITIAL APPLICATION SCREEN

if st.session_state.factory is None:

    st.info(
        "Configure the factory using the sidebar "
        "and select Run Factory Simulation."
    )

    st.stop()


# LOAD SIMULATION RESULTS

factory = st.session_state.factory

summary = factory.get_summary()

performance = factory.get_performance()

production = factory.get_production_data()

machine_history = factory.get_machine_history()

maintenance = factory.get_maintenance_data()

quality = factory.quality.get_data()


# DASHBOARD NAVIGATION

tabs = st.tabs([
    "Factory Overview",
    "Production Analytics",
    "Quality Control",
    "Predictive Maintenance",
    "Optimisation",
    "Reports"
])


# FACTORY OVERVIEW

with tabs[0]:

    st.header("Factory Performance Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Completed Units",
        summary["Completed Units"]
    )

    col2.metric(
        "Throughput",
        f"{summary['Throughput (units/hr)']:.2f} /hr"
    )

    col3.metric(
        "Production Yield",
        f"{summary['Production Yield (%)']:.2f}%"
    )

    col4.metric(
        "Mean Machine OEE",
        f"{performance['OEE (%)'].mean():.2f}%"
    )

    col5, col6, col7, col8 = st.columns(4)

    col5.metric(
        "Rejected Units",
        summary["Rejected Units"]
    )

    col6.metric(
        "Work in Progress",
        summary["Work in Progress"]
    )

    col7.metric(
        "Maintenance Events",
        summary["Maintenance Events"]
    )

    col8.metric(
        "Machine Downtime",
        f"{summary['Machine Downtime (min)']:.1f} min"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Equipment Utilisation")

        fig = px.bar(
            performance,
            x="Machine",
            y="Utilisation (%)",
            color="Utilisation (%)",
            color_continuous_scale="Blues",
            template="plotly_dark"
        )

        fig.update_layout(
            xaxis_title="",
            coloraxis_showscale=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        st.subheader("Equipment Health History")

        fig = px.line(
            machine_history,
            x="Time",
            y="Health (%)",
            color="Machine",
            template="plotly_dark"
        )

        fig.update_layout(
            xaxis_title="Simulation time (min)"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.subheader("Current Equipment Status")

    machine_status = pd.DataFrame([
        machine.get_status()
        for machine in factory.machines
    ])

    st.dataframe(
        machine_status,
        use_container_width=True,
        hide_index=True
    )



# PRODUCTION ANALYTICS

with tabs[1]:

    st.header("Production Analytics")

    st.caption(
        "Manufacturing performance, capacity analysis "
        "and production flow monitoring"
    )

    # PRODUCTION OUTCOMES

    outcomes = pd.DataFrame({
        "Outcome": [
            "Completed",
            "Rejected",
            "Interrupted",
            "Work in Progress"
        ],
        "Units": [
            summary["Completed Units"],
            summary["Rejected Units"],
            summary["Interrupted Units"],
            summary["Work in Progress"]
        ]
    })

    left, right = st.columns(2)

    with left:

        st.subheader("Production Outcomes")

        fig = px.pie(
            outcomes,
            names="Outcome",
            values="Units",
            hole=0.55,
            color="Outcome",
            color_discrete_map={
                "Completed": "#22c55e",
                "Rejected": "#ef4444",
                "Interrupted": "#f59e0b",
                "Work in Progress": "#3b82f6"
            },
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        st.subheader("Overall Equipment Effectiveness")

        fig = px.bar(
            performance,
            x="Machine",
            y="OEE (%)",
            color="OEE (%)",
            color_continuous_scale="RdYlGn",
            range_color=[0, 100],
            template="plotly_dark"
        )

        fig.update_layout(
            xaxis_title="",
            coloraxis_showscale=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    # OEE COMPONENT BREAKDOWN

    st.subheader("OEE Component Breakdown")

    oee_data = performance.melt(
        id_vars=["Machine"],
        value_vars=[
            "Availability (%)",
            "Performance (%)",
            "Quality (%)"
        ],
        var_name="Metric",
        value_name="Percentage"
    )

    fig = px.bar(
        oee_data,
        x="Machine",
        y="Percentage",
        color="Metric",
        barmode="group",
        template="plotly_dark"
    )

    fig.update_layout(
        xaxis_title="",
        yaxis_title="Percentage (%)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()

    # BOTTLENECK ANALYSIS

    st.subheader("Bottleneck Analysis")

    bottleneck = performance.loc[
        performance["Utilisation (%)"].idxmax()
    ]

    theoretical_bottleneck = max(
        factory.machines,
        key=lambda machine: machine.cycle_time
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Highest Utilisation",
        bottleneck["Machine"]
    )

    col2.metric(
        "Equipment Utilisation",
        f"{bottleneck['Utilisation (%)']:.2f}%"
    )

    col3.metric(
        "Theoretical Line Capacity",
        f"{60 / theoretical_bottleneck.cycle_time:.2f} /hr"
    )

    st.warning(
        f"Theoretical capacity constraint: "
        f"{theoretical_bottleneck.name}. "
        f"Cycle time: "
        f"{theoretical_bottleneck.cycle_time} minutes."
    )

    # QUEUE ANALYSIS

    queue_data = factory.get_queue_data()

    if not queue_data.empty:

        st.subheader("Production Queue History")

        fig = px.line(
            queue_data,
            x="Time",
            y="Queue Length",
            color="Machine",
            template="plotly_dark"
        )

        fig.update_layout(
            xaxis_title="Simulation time (min)",
            yaxis_title="Queued components"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        queue_summary = (
            queue_data.groupby("Machine")
            ["Queue Length"]
            .agg(["mean", "max"])
            .reset_index()
        )

        queue_summary.columns = [
            "Machine",
            "Mean Observed Queue",
            "Maximum Observed Queue"
        ]

        st.dataframe(
            queue_summary.round(2),
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # LEAD TIME ANALYSIS

    st.subheader("Production Lead Time Analysis")

    if not production.empty:

        completed = production[
            production["Status"] == "Completed"
        ]

        if not completed.empty:

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Average Lead Time",
                f"{completed['Lead Time'].mean():.2f} min"
            )

            col2.metric(
                "Average Waiting Time",
                f"{completed['Waiting Time'].mean():.2f} min"
            )

            col3.metric(
                "Maximum Lead Time",
                f"{completed['Lead Time'].max():.2f} min"
            )

            left, right = st.columns(2)

            with left:

                fig = px.histogram(
                    completed,
                    x="Lead Time",
                    nbins=25,
                    title="Component Lead Time Distribution",
                    template="plotly_dark"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            with right:

                fig = px.scatter(
                    completed,
                    x="Component ID",
                    y="Waiting Time",
                    color="Lead Time",
                    title="Component Waiting Times",
                    template="plotly_dark"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        else:

            st.info(
                "No completed components available "
                "for lead time analysis."
            )

    else:

        st.info("No production records available.")

    st.divider()

    # DETAILED PERFORMANCE TABLE

    st.subheader("Detailed Equipment Performance")

    st.dataframe(
        performance.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Production History")

    st.dataframe(
        production,
        use_container_width=True,
        hide_index=True
    )




# QUALITY CONTROL

with tabs[2]:

    st.header("Statistical Quality Control")

    st.caption(
        "Dimensional inspection, process capability "
        "and statistical process monitoring"
    )

    if quality.empty:

        st.info(
            "No dimensional inspection records available."
        )

    else:

        statistics = factory.quality.get_statistics()

        capability = factory.quality.calculate_capability()

        # QUALITY PERFORMANCE INDICATORS

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Inspected Units",
            statistics["Inspected Units"]
        )

        col2.metric(
            "Accepted Units",
            statistics["Accepted Units"]
        )

        col3.metric(
            "Rejected Units",
            statistics["Rejected Units"]
        )

        col4.metric(
            "Acceptance Rate",
            f"{statistics['Acceptance Rate (%)']:.2f}%"
        )

        st.divider()

        # DIMENSIONAL SPECIFICATIONS

        st.subheader("Engineering Specifications")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Nominal Diameter",
            f"{factory.quality.nominal:.2f} mm"
        )

        col2.metric(
            "Lower Specification Limit",
            f"{factory.quality.lsl:.2f} mm"
        )

        col3.metric(
            "Upper Specification Limit",
            f"{factory.quality.usl:.2f} mm"
        )

        # DIMENSIONAL DISTRIBUTION

        st.subheader("Dimensional Distribution")

        fig = px.histogram(
            quality,
            x="Diameter (mm)",
            color="Result",
            nbins=35,
            color_discrete_map={
                "Pass": "#22c55e",
                "Fail": "#ef4444"
            },
            template="plotly_dark"
        )

        fig.add_vline(
            x=factory.quality.nominal,
            line_dash="dash",
            line_color="#22c55e",
            annotation_text="Nominal"
        )

        fig.add_vline(
            x=factory.quality.lsl,
            line_dash="dash",
            line_color="#ef4444",
            annotation_text="LSL"
        )

        fig.add_vline(
            x=factory.quality.usl,
            line_dash="dash",
            line_color="#ef4444",
            annotation_text="USL"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.divider()

        # PROCESS CAPABILITY

        st.subheader("Process Capability Analysis")

        cp = capability.get("Cp")
        cpk = capability.get("Cpk")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Cp",
            f"{cp:.3f}" if cp is not None else "N/A"
        )

        col2.metric(
            "Cpk",
            f"{cpk:.3f}" if cpk is not None else "N/A"
        )

        col3.metric(
            "Mean Diameter",
            f"{statistics['Mean Diameter (mm)']:.4f} mm"
        )

        col4.metric(
            "Standard Deviation",
            f"{statistics['Standard Deviation (mm)']:.4f} mm"
        )

        if cpk is not None:

            if cpk >= 1.67:

                st.success(
                    "Process assessment: Highly Capable"
                )

            elif cpk >= 1.33:

                st.success(
                    "Process assessment: Capable"
                )

            elif cpk >= 1.0:

                st.warning(
                    "Process assessment: Marginally Capable"
                )

            else:

                st.error(
                    "Process assessment: Not Capable"
                )

        st.caption(
            "Capability estimates use overall sample "
            "variation rather than within-subgroup variation."
        )

        st.divider()

        # STATISTICAL PROCESS CONTROL

        st.subheader("SPC Control Chart")

        if len(quality) >= 30:

            control = factory.quality.get_control_chart(
                baseline_size=30
            )

            baseline = quality["Diameter (mm)"].iloc[:30]

            center = baseline.mean()

            standard_deviation = baseline.std(ddof=1)

            ucl = center + 3 * standard_deviation

            lcl = center - 3 * standard_deviation

            fig = px.scatter(
                control,
                x="Component ID",
                y="Diameter (mm)",
                color="Out of Control",
                color_discrete_map={
                    False: "#3b82f6",
                    True: "#ef4444"
                },
                template="plotly_dark"
            )

            fig.add_hline(
                y=center,
                line_color="#22c55e",
                annotation_text="Center Line"
            )

            fig.add_hline(
                y=ucl,
                line_dash="dash",
                line_color="#ef4444",
                annotation_text="UCL"
            )

            fig.add_hline(
                y=lcl,
                line_dash="dash",
                line_color="#ef4444",
                annotation_text="LCL"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            out_of_control = int(
                control["Out of Control"].sum()
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Upper Control Limit",
                f"{ucl:.4f} mm"
            )

            col2.metric(
                "Lower Control Limit",
                f"{lcl:.4f} mm"
            )

            col3.metric(
                "Out-of-Control Measurements",
                out_of_control
            )

            if out_of_control > 0:

                st.warning(
                    "Potential process instability detected. "
                    "Investigate unusual process variation."
                )

            else:

                st.success(
                    "No measurements outside the "
                    "calculated control limits."
                )

        else:

            st.info(
                "At least 30 measurements are required "
                "to establish the control chart baseline."
            )

        st.divider()

        # MACHINE HEALTH AND QUALITY RELATIONSHIP

        st.subheader("Equipment Degradation and Quality")

        fig = px.scatter(
            quality,
            x="Machine Health (%)",
            y="Deviation (mm)",
            color="Result",
            color_discrete_map={
                "Pass": "#22c55e",
                "Fail": "#ef4444"
            },
            template="plotly_dark"
        )

        fig.add_hline(
            y=0,
            line_color="#22c55e"
        )

        fig.add_hline(
            y=factory.quality.tolerance,
            line_dash="dash",
            line_color="#ef4444"
        )

        fig.add_hline(
            y=-factory.quality.tolerance,
            line_dash="dash",
            line_color="#ef4444"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # INSPECTION RECORDS

        st.subheader("Dimensional Inspection Records")

        st.dataframe(
            quality,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            label="Download Quality Inspection Data",
            data=quality.to_csv(index=False),
            file_name="forgeiq_quality_inspection.csv",
            mime="text/csv"
        )


# PREDICTIVE MAINTENANCE

with tabs[3]:

    st.header("Predictive Maintenance")

    st.caption(
        "Equipment condition monitoring, reliability "
        "analysis and maintenance decision support"
    )

    # EQUIPMENT CONDITION ASSESSMENT

    from maintenance import MaintenanceMonitor

    condition_monitor = MaintenanceMonitor()

    conditions = condition_monitor.inspect_factory(
        factory.machines
    )

    healthy = int(
        (conditions["Condition"] == "Healthy").sum()
    )

    warning = int(
        (conditions["Condition"] == "Warning").sum()
    )

    critical = int(
        (conditions["Condition"] == "Critical").sum()
    )

    failed = int(
        (conditions["Condition"] == "Failed").sum()
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Healthy Machines", healthy)
    col2.metric("Warning Machines", warning)
    col3.metric("Critical Machines", critical)
    col4.metric("Failed Machines", failed)

    st.divider()

    # EQUIPMENT CONDITION CARDS

    st.subheader("Equipment Condition Assessment")

    for _, row in conditions.iterrows():

        with st.container(border=True):

            st.markdown(
                f"### {row['Machine']}"
            )

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Health",
                f"{row['Health (%)']:.2f}%"
            )

            col2.metric(
                "Temperature",
                f"{row['Temperature (C)']:.2f} C"
            )

            col3.metric(
                "Vibration",
                f"{row['Vibration (mm/s)']:.2f} mm/s"
            )

            col4.metric(
                "Condition",
                row["Condition"]
            )

            st.progress(
                float(
                    np.clip(
                        row["Health (%)"] / 100,
                        0,
                        1
                    )
                )
            )

            action = row["Recommended Action"]

            if row["Condition"] == "Healthy":

                st.success(action)

            elif row["Condition"] == "Warning":

                st.warning(action)

            else:

                st.error(action)

            if row["Warnings"]:

                st.caption(row["Warnings"])

            if row["Critical Alerts"]:

                st.caption(row["Critical Alerts"])

    st.divider()

    # EQUIPMENT TREND MONITORING

    st.subheader("Equipment Condition Trends")

    selected_machine = st.selectbox(
        "Select equipment",
        [machine.name for machine in factory.machines],
        key="maintenance_machine"
    )

    selected_history = machine_history[
        machine_history["Machine"] == selected_machine
    ]

    if not selected_history.empty:

        # HEALTH TREND

        fig = px.line(
            selected_history,
            x="Time",
            y="Health (%)",
            title="Equipment Health Over Time",
            template="plotly_dark"
        )

        fig.add_hline(
            y=75,
            line_dash="dash",
            line_color="#f59e0b",
            annotation_text="Warning"
        )

        fig.add_hline(
            y=40,
            line_dash="dash",
            line_color="#ef4444",
            annotation_text="Critical"
        )

        fig.update_traces(
            line_color="#3b82f6"
        )

        fig.update_layout(
            xaxis_title="Simulation time (min)",
            yaxis_range=[0, 105]
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        left, right = st.columns(2)

        # TEMPERATURE TREND

        with left:

            fig = px.line(
                selected_history,
                x="Time",
                y="Temperature (C)",
                title="Temperature Monitoring",
                template="plotly_dark"
            )

            fig.update_traces(
                line_color="#f97316"
            )

            fig.add_hline(
                y=65,
                line_dash="dash",
                line_color="#f59e0b",
                annotation_text="Warning"
            )

            fig.add_hline(
                y=85,
                line_dash="dash",
                line_color="#ef4444",
                annotation_text="Critical"
            )

            fig.update_layout(
                xaxis_title="Simulation time (min)"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        # VIBRATION TREND

        with right:

            fig = px.line(
                selected_history,
                x="Time",
                y="Vibration (mm/s)",
                title="Vibration Monitoring",
                template="plotly_dark"
            )

            fig.update_traces(
                line_color="#a855f7"
            )

            fig.add_hline(
                y=4.5,
                line_dash="dash",
                line_color="#f59e0b",
                annotation_text="Warning"
            )

            fig.add_hline(
                y=7.1,
                line_dash="dash",
                line_color="#ef4444",
                annotation_text="Critical"
            )

            fig.update_layout(
                xaxis_title="Simulation time (min)"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    st.divider()

    # REMAINING USEFUL LIFE

    st.subheader("Remaining Useful Life Estimation")

    fig = px.bar(
        conditions,
        x="Machine",
        y="Estimated Remaining Hours",
        color="Condition",
        color_discrete_map={
            "Healthy": "#22c55e",
            "Warning": "#f59e0b",
            "Critical": "#ef4444",
            "Failed": "#991b1b"
        },
        template="plotly_dark"
    )

    fig.update_layout(
        xaxis_title="",
        yaxis_title="Estimated operating hours"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "Remaining useful life is estimated using "
        "an assumed linear equipment wear model. "
        "Actual intervention may be required earlier."
    )

    st.dataframe(
        conditions[[
            "Machine",
            "Condition",
            "Estimated Remaining Cycles",
            "Estimated Remaining Hours",
            "Recommended Action"
        ]],
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # MAINTENANCE INTERVENTION HISTORY

    st.subheader("Maintenance Intervention History")

    if maintenance.empty:

        st.info(
            "No completed maintenance interventions "
            "recorded during this simulation."
        )

    else:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Completed Interventions",
            len(maintenance)
        )

        col2.metric(
            "Completed Maintenance Downtime",
            f"{maintenance['Duration (min)'].sum():.1f} min"
        )

        col3.metric(
            "Average Maintenance Duration",
            f"{maintenance['Duration (min)'].mean():.1f} min"
        )

        maintenance_summary = (
            maintenance.groupby("Machine")
            ["Duration (min)"]
            .sum()
            .reset_index()
        )

        fig = px.bar(
            maintenance_summary,
            x="Machine",
            y="Duration (min)",
            title="Maintenance Downtime by Equipment",
            color="Machine",
            template="plotly_dark"
        )

        fig.update_layout(
            xaxis_title="",
            showlegend=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            maintenance,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            label="Download Maintenance History",
            data=maintenance.to_csv(index=False),
            file_name="forgeiq_maintenance_history.csv",
            mime="text/csv"
        )

    st.divider()

    # MAINTENANCE PRIORITY TABLE

    st.subheader("Maintenance Priority Register")

    st.dataframe(
        conditions,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="Download Equipment Condition Report",
        data=conditions.to_csv(index=False),
        file_name="forgeiq_equipment_conditions.csv",
        mime="text/csv"
    )


# OPTIMISATION

with tabs[4]:

    st.header("Production Optimisation")

    st.caption(
        "Monte Carlo simulation, capacity planning "
        "and constrained production optimisation"
    )

    # OPTIMISATION CONFIGURATION

    st.subheader("Experiment Configuration")

    col1, col2, col3 = st.columns(3)

    with col1:

        opt_duration = st.number_input(
            "Experiment duration (hours)",
            min_value=1,
            max_value=48,
            value=8,
            key="opt_duration"
        )

        opt_health = st.slider(
            "Starting equipment health (%)",
            min_value=10,
            max_value=100,
            value=100,
            key="opt_health"
        )

    with col2:

        replications = st.number_input(
            "Replications per scenario",
            min_value=1,
            max_value=30,
            value=5
        )

        opt_maintenance = st.toggle(
            "Enable automatic maintenance",
            value=True,
            key="opt_maintenance"
        )

    with col3:

        maximum_wip = st.number_input(
            "Maximum work in progress",
            min_value=0,
            max_value=500,
            value=20
        )

        maximum_waiting = st.number_input(
            "Maximum average waiting time (min)",
            min_value=0.0,
            max_value=500.0,
            value=15.0
        )

    arrival_intervals = st.multiselect(
        "Production arrival intervals (min)",
        options=[
            0.5, 1.0, 1.5, 2.0,
            2.5, 3.0, 3.5, 4.0,
            4.5, 5.0, 6.0, 8.0, 10.0
        ],
        default=[
            1.0, 1.5, 2.0, 2.5,
            3.0, 3.5, 4.0, 5.0
        ]
    )

    total_experiments = (
        len(arrival_intervals) * replications
    )

    st.info(
        f"Total simulated factory shifts: "
        f"{total_experiments}"
    )

    # SESSION STATE

    if "optimiser" not in st.session_state:

        st.session_state.optimiser = None

    if "optimisation_config" not in st.session_state:

        st.session_state.optimisation_config = None

    # RUN OPTIMISATION

    if st.button(
        "Run Production Optimisation",
        type="primary"
    ):

        if not arrival_intervals:

            st.error(
                "Select at least one arrival interval."
            )

        else:

            optimiser = ProductionOptimiser(
                duration=opt_duration * 60,
                initial_health=opt_health,
                replications=int(replications)
            )

            progress = st.progress(0.0)

            status = st.empty()

            for index, interval in enumerate(
                sorted(arrival_intervals)
            ):

                status.text(
                    f"Evaluating arrival interval: "
                    f"{interval} minutes"
                )

                optimiser.evaluate_scenario(
                    arrival_interval=interval,
                    auto_maintenance=opt_maintenance
                )

                progress.progress(
                    (index + 1) / len(arrival_intervals)
                )

            st.session_state.optimiser = optimiser

            st.session_state.optimisation_config = {
                "Duration (hours)": opt_duration,
                "Initial Health (%)": opt_health,
                "Replications": int(replications),
                "Automatic Maintenance": opt_maintenance,
                "Arrival Intervals": sorted(
                    arrival_intervals
                )
            }

            status.success(
                "Optimisation experiment complete."
            )

    # DISPLAY OPTIMISATION RESULTS

    if st.session_state.optimiser is not None:

        optimiser = st.session_state.optimiser

        results = optimiser.get_results()

        results = results.sort_values(
            "Input Rate (units/hr)"
        )

        config = st.session_state.optimisation_config

        if config:

            st.caption(
                f"Displayed experiment: "
                f"{config['Duration (hours)']} hours | "
                f"{config['Initial Health (%)']}% health | "
                f"{config['Replications']} replications | "
                f"Maintenance: "
                f"{config['Automatic Maintenance']}"
            )

        best = optimiser.get_best_throughput()

        recommended = (
            optimiser.get_recommended_scenario(
                maximum_wip=maximum_wip,
                maximum_waiting=maximum_waiting
            )
        )

        st.divider()

        # MAXIMUM THROUGHPUT

        st.subheader("Maximum Throughput Scenario")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Maximum Throughput",
            f"{best['Throughput (units/hr)']:.2f} /hr"
        )

        col2.metric(
            "Arrival Interval",
            f"{best['Arrival Interval (min)']:.2f} min"
        )

        col3.metric(
            "Work in Progress",
            f"{best['Work in Progress']:.1f}"
        )

        col4.metric(
            "Average Waiting",
            f"{best['Average Waiting Time (min)']:.1f} min"
        )

        st.divider()

        # RECOMMENDED OPERATING CONDITIONS

        st.subheader("Recommended Operating Conditions")

        if recommended:

            st.success(
                "A feasible production configuration "
                "has been identified."
            )

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Recommended Arrival Interval",
                f"{recommended['Arrival Interval (min)']:.2f} min"
            )

            col2.metric(
                "Recommended Throughput",
                f"{recommended['Throughput (units/hr)']:.2f} /hr"
            )

            col3.metric(
                "Work in Progress",
                f"{recommended['Work in Progress']:.1f}"
            )

            col4.metric(
                "Average Waiting",
                f"{recommended['Average Waiting Time (min)']:.1f} min"
            )

            throughput_loss = (
                best["Throughput (units/hr)"]
                - recommended["Throughput (units/hr)"]
            )

            wip_reduction = (
                best["Work in Progress"]
                - recommended["Work in Progress"]
            )

            waiting_reduction = (
                best["Average Waiting Time (min)"]
                - recommended["Average Waiting Time (min)"]
            )

            st.subheader("Optimisation Trade-Off")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Throughput Sacrificed",
                f"{throughput_loss:.2f} /hr"
            )

            col2.metric(
                "WIP Reduction",
                f"{wip_reduction:.1f} units"
            )

            col3.metric(
                "Waiting Time Reduction",
                f"{waiting_reduction:.1f} min"
            )

        else:

            st.warning(
                "No tested configuration satisfies "
                "the selected operating constraints. "
                "Adjust the constraints or test "
                "additional arrival intervals."
            )

        st.divider()

        # THROUGHPUT ANALYSIS

        st.subheader("Production Throughput Analysis")

        fig = px.line(
            results,
            x="Input Rate (units/hr)",
            y="Throughput (units/hr)",
            error_y="Throughput Std Dev",
            markers=True,
            template="plotly_dark"
        )

        fig.add_vline(
            x=24,
            line_dash="dash",
            line_color="#f59e0b",
            annotation_text="Theoretical CNC Capacity"
        )

        if recommended:

            fig.add_scatter(
                x=[
                    recommended["Input Rate (units/hr)"]
                ],
                y=[
                    recommended["Throughput (units/hr)"]
                ],
                mode="markers",
                marker=dict(
                    size=16,
                    color="#22c55e",
                    symbol="star"
                ),
                name="Recommended Scenario"
            )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.caption(
            "Error bars represent one standard deviation "
            "of throughput across simulation replications."
        )

        # CONGESTION ANALYSIS

        st.subheader("Production Congestion Analysis")

        left, right = st.columns(2)

        with left:

            fig = px.line(
                results,
                x="Input Rate (units/hr)",
                y="Work in Progress",
                markers=True,
                title="Work in Progress",
                template="plotly_dark"
            )

            fig.add_hline(
                y=maximum_wip,
                line_dash="dash",
                line_color="#ef4444",
                annotation_text="Maximum WIP"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with right:

            fig = px.line(
                results,
                x="Input Rate (units/hr)",
                y="Average Waiting Time (min)",
                markers=True,
                title="Average Waiting Time",
                template="plotly_dark"
            )

            fig.add_hline(
                y=maximum_waiting,
                line_dash="dash",
                line_color="#ef4444",
                annotation_text="Maximum Waiting"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.divider()

        # FEASIBILITY ANALYSIS

        st.subheader("Operating Feasibility Analysis")

        results["Feasibility"] = np.where(
            (
                results["Work in Progress"]
                <= maximum_wip
            )
            &
            (
                results["Average Waiting Time (min)"]
                <= maximum_waiting
            ),
            "Feasible",
            "Infeasible"
        )

        fig = px.scatter(
            results,
            x="Work in Progress",
            y="Throughput (units/hr)",
            color="Feasibility",
            size="Input Rate (units/hr)",
            hover_data=[
                "Arrival Interval (min)",
                "Average Waiting Time (min)",
                "Yield (%)"
            ],
            color_discrete_map={
                "Feasible": "#22c55e",
                "Infeasible": "#ef4444"
            },
            template="plotly_dark"
        )

        fig.add_vline(
            x=maximum_wip,
            line_dash="dash",
            line_color="#f59e0b"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.divider()

        # QUALITY AND EFFICIENCY

        st.subheader("Quality and Equipment Efficiency")

        left, right = st.columns(2)

        with left:

            fig = px.line(
                results,
                x="Input Rate (units/hr)",
                y="Yield (%)",
                markers=True,
                title="Production Yield",
                template="plotly_dark"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with right:

            fig = px.line(
                results,
                x="Input Rate (units/hr)",
                y="Mean Machine OEE (%)",
                markers=True,
                title="Mean Machine OEE",
                template="plotly_dark"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        # EXPERIMENT RESULTS

        st.subheader("Complete Experiment Results")

        st.dataframe(
            results.round(2),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            label="Download Optimisation Results",
            data=results.to_csv(index=False),
            file_name="forgeiq_optimisation_results.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "Configure the experiment and select "
            "Run Production Optimisation."
        )



# REPORTS

with tabs[5]:

    st.header("Engineering Reports")

    st.caption(
        "Automated manufacturing performance "
        "documentation and engineering data export"
    )

    # REPORT OVERVIEW

    st.subheader("Report Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Equipment Stations",
        len(factory.machines)
    )

    col2.metric(
        "Production Records",
        len(production)
    )

    col3.metric(
        "Quality Records",
        len(quality)
    )

    col4.metric(
        "Maintenance Records",
        len(maintenance)
    )

    st.divider()

    # REPORT CONFIGURATION

    st.subheader("Report Configuration")

    report_name = st.text_input(
        "Report filename",
        value="ForgeIQ_Engineering_Report"
    )

    include_optimisation = st.checkbox(
        "Include optimisation experiment results",
        value=True
    )

    report_optimiser = None

    if include_optimisation:

        report_optimiser = st.session_state.get(
            "optimiser"
        )

        if report_optimiser is None:

            st.info(
                "No optimisation experiment has been run. "
                "The optimisation worksheet will contain "
                "an information message."
            )

        else:

            st.success(
                "Optimisation experiment results available."
            )

            st.caption(
                "The optimisation results are from the "
                "most recent separate optimisation experiment."
            )

    # REPORT CONTENTS

    st.subheader("Report Contents")

    report_contents = pd.DataFrame({

        "Worksheet": [
            "Executive Summary",
            "Equipment Performance",
            "Production History",
            "Quality Inspection",
            "Process Capability",
            "Maintenance History",
            "Equipment History",
            "Optimisation"
        ],

        "Description": [
            "Factory performance indicators",
            "OEE and equipment efficiency",
            "Individual component production records",
            "Dimensional inspection measurements",
            "Statistical quality analysis",
            "Maintenance interventions and downtime",
            "Equipment condition monitoring",
            "Production optimisation experiments"
        ],

        "Records": [
            "Summary",
            str(len(performance)),
            str(len(production)),
            str(len(quality)),
            "Summary",
            str(len(maintenance)),
            str(len(machine_history)),
            str(len(report_optimiser.get_results()))
            if report_optimiser is not None
            else "Not included"
        ]
    })

    st.dataframe(
        report_contents,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # REPORT PREVIEW

    st.subheader("Executive Summary Preview")

    report_generator = EngineeringReport(
        factory=factory,
        optimisation=report_optimiser
    )

    executive_summary = (
        report_generator.get_executive_summary()
    )

    st.dataframe(
        executive_summary,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # EXCEL REPORT DOWNLOAD

    st.subheader("Download Engineering Report")

    safe_filename = "".join(
        character
        for character in report_name
        if character.isalnum()
        or character in ("_", "-", " ")
    ).strip()

    if not safe_filename:

        safe_filename = "ForgeIQ_Engineering_Report"

    with st.spinner("Preparing Excel workbook..."):

        excel_report = (
            report_generator.generate_report()
        )

    report_size = (
        len(excel_report.getvalue()) / 1024
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Worksheets",
        8
    )

    col2.metric(
        "File Format",
        "XLSX"
    )

    col3.metric(
        "Report Size",
        f"{report_size:.1f} KB"
    )

    st.download_button(
        label="Download Complete Engineering Report",
        data=excel_report.getvalue(),
        file_name=f"{safe_filename}.xlsx",
        mime=(
            "application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet"
        ),
        type="primary",
        use_container_width=True
    )

    st.divider()

    # INDIVIDUAL DATA EXPORTS

    st.subheader("Individual Dataset Downloads")

    export_datasets = {

        "Equipment Performance": performance,

        "Production History": production,

        "Quality Inspection": quality,

        "Maintenance History": maintenance,

        "Equipment History": machine_history,

        "Production Queues": factory.get_queue_data()
    }

    if report_optimiser is not None:

        export_datasets["Optimisation Results"] = (
            report_optimiser.get_results()
        )

    columns = st.columns(2)

    for index, (name, dataset) in enumerate(
        export_datasets.items()
    ):

        with columns[index % 2]:

            with st.container(border=True):

                st.markdown(f"**{name}**")

                st.caption(
                    f"{len(dataset)} records available"
                )

                st.download_button(
                    label=f"Download {name}",
                    data=dataset.to_csv(index=False),
                    file_name=(
                        "forgeiq_"
                        + name.lower().replace(" ", "_")
                        + ".csv"
                    ),
                    mime="text/csv",
                    key=f"export_dataset_{index}",
                    disabled=dataset.empty,
                    use_container_width=True
                )

    st.divider()

    # ENGINEERING DISCLAIMER

    st.caption(
        "ForgeIQ is an engineering simulation and "
        "educational decision-support platform. "
        "All generated reports contain simulated "
        "manufacturing data and are not certified "
        "industrial performance assessments."
    )
