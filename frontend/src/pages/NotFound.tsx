import { useLocation, Link } from "react-router-dom";
import { useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Home, ArrowLeft, FileQuestion } from "lucide-react";

const NotFound = () => {
  const location = useLocation();

  useEffect(() => {
    console.error("404 Error: User attempted to access non-existent route:", location.pathname);
  }, [location.pathname]);

  return (
    <div className="flex min-h-screen items-center justify-center px-4">
      <div className="w-full max-w-2xl text-center">
        {/* Glass Container */}
        <div className="glass-strong rounded-3xl p-12 shadow-2xl">
          {/* Icon */}
          <div className="mb-8 flex justify-center">
            <div className="glass rounded-full p-6 shadow-lg">
              <FileQuestion className="h-20 w-20 text-primary" strokeWidth={1.5} />
            </div>
          </div>

          {/* 404 Message */}
          <div className="mb-8">
            <h1 className="mb-4 text-8xl font-bold tracking-tight text-primary">404</h1>
            <h2 className="mb-3 text-3xl font-bold tracking-tight">Page Not Found</h2>
            <p className="text-lg text-muted-foreground max-w-md mx-auto">
              The page you're looking for doesn't exist or has been moved.
            </p>
            {location.pathname && (
              <p className="mt-4 text-sm text-muted-foreground/70 font-mono glass-subtle rounded-lg px-4 py-2 inline-block">
                {location.pathname}
              </p>
            )}
          </div>

          {/* Action Buttons */}
          <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
            <Button
              asChild
              size="lg"
              className="shadow-lg hover:shadow-xl transition-all duration-300 hover:scale-105"
            >
              <Link to="/">
                <Home className="mr-2 h-5 w-5" />
                Go to Dashboard
              </Link>
            </Button>
            <Button
              asChild
              variant="outline"
              size="lg"
              className="glass-subtle hover:glass transition-all duration-300 hover:scale-105"
              onClick={() => window.history.back()}
            >
              <button type="button">
                <ArrowLeft className="mr-2 h-5 w-5" />
                Go Back
              </button>
            </Button>
          </div>
        </div>

        {/* Help Text */}
        <p className="mt-8 text-sm text-muted-foreground">
          If you believe this is an error, please contact support
        </p>
      </div>
    </div>
  );
};

export default NotFound;
