workspace "ARCH-007 violation" "Architecture scenario containing an external boundary violation" {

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

      database = container "Database" {
        tags "database" "persistence layer"
      }

      external_partner = container "External Partner" {
        tags "external"
      }

      # Valid baseline dependencies
      frontend -> api "Calls" "HTTPS"
      api -> backend "Uses"
      backend -> database "Uses"

      # Intentional ARCH-007 violation:
      # External component bypasses the API boundary.
      external_partner -> backend "Calls" "HTTPS"
    }

    Software_Developer -> softwaresystem__1 "Uses"
  }

  views {

    systemLandscape "system-landscape-arch-007" {
      include *
      autoLayout tb
      title "System Landscape"
    }

    container softwaresystem__1 "container-arch-007" {
      include *
      autoLayout tb
      title "Container View: ARCH-007 Violation"
    }
  }
}