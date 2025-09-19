import { type RouteConfig, index, route } from "@react-router/dev/routes";

export default [
    index("routes/home.tsx"),
    route("/job-postings", "routes/job-postings.tsx")
] satisfies RouteConfig;
