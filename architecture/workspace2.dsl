workspace "ARCH-002 violation" "Architecture scenario containing a circular dependency" {

  model {
    Software_Developer = person "Person" "A person who uses the system" "Person"
    softwaresystem__1 = softwareSystem "Software System" {
      description "A software system"
      tags "Software System"
      softwaresystem__1__container = container "Frontend" {
        tags "webapp" "ui layer" "web browser"
      }
      softwaresystem__1__container__1 = container "Backend" {
        tags "application" "service layer"
      }
      softwaresystem__1__container__2 = container "Database" {
        tags "database" "persistence layer"
      }
      softwaresystem__1__container__3 = container "API" {
        tags "api layer" "api"
      }
      softwaresystem__1__container -> softwaresystem__1__container__3 "Calls" "HTTPS"
      softwaresystem__1__container__3 -> softwaresystem__1__container__1 "Uses"
      softwaresystem__1__container__1 -> softwaresystem__1__container__2 "Uses"
      softwaresystem__1__container__4 = container "Worker Service" {
        tags "Worker" "service layer" "application"
      }
      softwaresystem__1__container__1 -> softwaresystem__1__container__4 "Uses"
      softwaresystem__1__container__4 -> softwaresystem__1__container__1 "Uses"
    }
    Software_Developer -> softwaresystem__1 "Uses"
  }

  views {
    systemLandscape "system-landscape-4045-d" {
      include *
      autoLayout tb
      title "System Landscape"
    }
    container softwaresystem__1 "container-softwaresystem-1-6026-d" {
      include *
      autoLayout tb
      title "Container View: Software System"
    }
    styles {
      element "_el.softwaresystem__1__container__1" {
        shape RoundedBox
      }
    }
  }

}
