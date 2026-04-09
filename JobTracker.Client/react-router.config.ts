import type { Config } from "@react-router/dev/config";

export default {
    // Config options...
    // Server-side render by default, to enable SPA mode set this to `false`
    // SSR disabled temporarily for Clerk integration (requires secret key for SSR)
    ssr: false,
} satisfies Config;
