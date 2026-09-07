workspace "ARCH-009 violation" "Architecture scenario containing a shared database dependency" {

  model {

    Software_Developer = person "Person" "A person who uses the system" "Person"

    softwaresystem__1 = softwareSystem "Software System" {
      description "A software system"
      tags "Software System"

      frontend = container "Frontend" {
        tags "webapp" "ui layer" "web browser"
      }

      api = container "API" {
        tags "api" "api layer"
      }

      backend = container "Backend" {
        tags "application" "service layer"
      }

      reporting = container "Reporting Service" {
        tags "application" "service layer"
      }

      database = container "Database" {
        tags "database" "persistence layer"
      }

      frontend -> api "Calls" "HTTPS"
      api -> backend "Uses"

      backend -> database "Uses"

      # Keep Reporting Service connected so it is not an orphan.
      api -> reporting "Uses"

      # Intentional ARCH-009 violation:
      # Two service-layer components share the same database.
      reporting -> database "Uses"
    }

    Software_Developer -> softwaresystem__1 "Uses"
  }

  views {

    systemLandscape "system-landscape-arch-009" {
      include *
      autoLayout tb
      title "System Landscape"
    }

    container softwaresystem__1 "container-arch-009" {
      include *
      autoLayout tb
      title "Container View: ARCH-009 Violation"
    }
  }
}