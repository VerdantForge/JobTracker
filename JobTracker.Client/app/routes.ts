import { type RouteConfig, index, route } from "@react-router/dev/routes";

export default [
    index("routes/home.tsx"),
    route("/job-postings", "routes/job-postings.tsx"),
    route("/profile", "routes/profile.tsx"),
    route("/sign-in", "routes/sign-in.tsx"),
    route("/sign-in/*", "routes/sign-in.$.tsx"),
    route("/sign-up", "routes/sign-up.tsx"),
    route("/sign-up/*", "routes/sign-up.$.tsx")
] satisfies RouteConfig;
