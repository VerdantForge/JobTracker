# Build stage
FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /src

# Copy csproj and restore dependencies
COPY JobTracker/JobTracker.csproj JobTracker/
RUN dotnet restore JobTracker/JobTracker.csproj

# Copy everything else and build
COPY JobTracker/ JobTracker/
WORKDIR /src/JobTracker
RUN dotnet build JobTracker.csproj -c Release -o /app/build

# Publish stage
FROM build AS publish
RUN dotnet publish JobTracker.csproj -c Release -o /app/publish /p:UseAppHost=false

# Runtime stage
FROM mcr.microsoft.com/dotnet/aspnet:8.0 AS final
WORKDIR /app
EXPOSE 5000
EXPOSE 5001

# for health checks
RUN apt-get update && apt-get install -y curl

# Copy published app
COPY --from=publish /app/publish .

# Set environment for ASP.NET Core
ENV ASPNETCORE_URLS=http://+:5000
ENV ASPNETCORE_ENVIRONMENT=Development

ENTRYPOINT ["dotnet", "JobTracker.dll"]
