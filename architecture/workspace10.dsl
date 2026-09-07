workspace "ARCH-010 violation" "Architecture scenario containing a forbidden direct service-to-service dependency" {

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

      # Intentional ARCH-010 violation:
      backend -> reporting "Uses"
    }

    Software_Developer -> softwaresystem__1 "Uses"
  }

  views {

    systemLandscape "system-landscape-arch-010" {
      include *
      autoLayout tb
      title "System Landscape"
    }

    container softwaresystem__1 "container-arch-010" {
      include *
      autoLayout tb
      title "Container View: ARCH-010 Violation"
    }
  }
}